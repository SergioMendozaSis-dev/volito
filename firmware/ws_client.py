"""Cliente WebSocket mínimo para MicroPython, sin librerías externas.

Soporta exactamente lo que este proyecto necesita: handshake inicial, envío
de frames de texto/binario del cliente (con máscara, como exige RFC 6455) y
recepción de frames de texto/binario del servidor (sin máscara). No soporta
fragmentación multi-frame ni mensajes mayores a 65535 bytes (de sobra para
el protocolo de este proyecto: JSON de control + bloques de audio de ~1KB).
"""

import time
import usocket as socket
import ubinascii
import ustruct

try:
    import urandom
except ImportError:
    import random as urandom


class WebSocketClient:
    def __init__(self, host, port, path, headers=None, use_ssl=None):
        self.host = host
        self.port = port
        self.path = path
        self.headers = headers or {}
        self.use_ssl = (port == 443) if use_ssl is None else use_ssl
        self.sock = None
        self.connected = False
        self._buffer = b""

    def connect(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        self.connected = False
        raw_sock = None
        try:
            import gc
            gc.collect()
            addr = socket.getaddrinfo(self.host, self.port)[0][-1]
            raw_sock = socket.socket()
            raw_sock.connect(addr)
            import gc
            gc.collect()
            print("Before ssl.wrap_socket, free RAM:", gc.mem_free(), "alloc:", gc.mem_alloc())
            if self.use_ssl:
                import ssl
                self.sock = ssl.wrap_socket(raw_sock, server_hostname=self.host)
            else:
                self.sock = raw_sock

            key_bytes = bytes(urandom.getrandbits(8) for _ in range(16))
            key = ubinascii.b2a_base64(key_bytes).strip().decode()

            host_hdr = self.host if self.port in (80, 443) else "{}:{}".format(self.host, self.port)
            request = (
                "GET {path} HTTP/1.1\r\n"
                "Host: {host_hdr}\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                "Sec-WebSocket-Key: {key}\r\n"
                "Sec-WebSocket-Version: 13\r\n"
            ).format(path=self.path, host_hdr=host_hdr, key=key)
            for name, value in self.headers.items():
                request += "{}: {}\r\n".format(name, value)
            request += "\r\n"
            self.sock.send(request.encode())

            response = b""
            while b"\r\n\r\n" not in response:
                chunk = self.sock.recv(512)
                if not chunk:
                    raise OSError("Conexión cerrada durante el handshake WebSocket")
                response += chunk
            status_line = response.split(b"\r\n", 1)[0]
            if b"101" not in status_line:
                raise OSError("Handshake WebSocket falló: %r" % status_line)

            self.sock.setblocking(False)
            self.connected = True
            self._buffer = b""
        except Exception as exc:
            self.connected = False
            if self.sock:
                try:
                    self.sock.close()
                except Exception:
                    pass
                self.sock = None
            elif raw_sock:
                try:
                    raw_sock.close()
                except Exception:
                    pass
            import gc
            gc.collect()
            raise exc

    def close(self, reason="unknown"):
        self.connected = False
        try:
            with open("close_reason.txt", "a") as f:
                f.write(str(time.ticks_ms()) + ": " + str(reason) + "\n")
        except Exception:
            pass
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        self._buffer = b""
        import gc
        gc.collect()

    def _send_frame(self, opcode, payload, timeout_ms=5000, drop_on_timeout=False):
        mask = b"\x00\x00\x00\x00"
        length = len(payload)
        header = bytearray()
        header.append(0x80 | opcode)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header += ustruct.pack(">H", length)
        else:
            raise ValueError("Payload demasiado grande para este cliente WS")
        header += mask
        return self._send_all(header + payload, timeout_ms=timeout_ms, drop_on_timeout=drop_on_timeout)

    def _send_all(self, data, timeout_ms=5000, drop_on_timeout=False):
        """send() sobre un socket no bloqueante puede enviar a medias o dar EAGAIN."""
        if not self.connected or self.sock is None:
            raise OSError("WebSocket no conectado")
        view = memoryview(data)
        sent = 0
        deadline = time.ticks_add(time.ticks_ms(), timeout_ms)
        while sent < len(data):
            if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
                if drop_on_timeout:
                    return False
                op = data[0] & 0x0F if len(data) > 0 else -1
                self.close("send_timeout_op_{}".format(hex(op)))
                raise OSError("Timeout enviando por WebSocket")
            try:
                n = self.sock.send(view[sent:])
                if n and n > 0:
                    sent += n
                else:
                    self._read_available()
                    time.sleep_ms(3)
            except OSError as exc:
                if exc.args and exc.args[0] in (11, 119):  # EAGAIN / EINPROGRESS
                    self._read_available()
                    time.sleep_ms(3)
                    continue
                self.close("send_oserror_" + str(exc))
                if drop_on_timeout:
                    return False
                raise
        return True

    def ping(self):
        return self._send_frame(0x9, b"ping", timeout_ms=800, drop_on_timeout=True)

    def pong(self, payload=b""):
        return self._send_frame(0xA, payload, timeout_ms=800, drop_on_timeout=True)

    def send_text(self, text):
        return self._send_frame(0x1, text.encode(), timeout_ms=4000, drop_on_timeout=False)

    def send_binary(self, data):
        return self._send_frame(0x2, data, timeout_ms=300, drop_on_timeout=True)

    def _read_available(self):
        if not self.sock:
            return
        try:
            chunk = self.sock.recv(2048)
        except OSError as exc:
            if exc.args and exc.args[0] in (11, 119):  # EAGAIN / EINPROGRESS
                return
            self.close("recv_oserror_" + str(exc))
            return
        if chunk == b"":
            self.close("recv_eof_b_empty")
            return
        if chunk:
            self._buffer += chunk

    def poll(self):
        """Devuelve (opcode, payload) de un frame completo si llegó, o None."""
        if not self.connected:
            return None
        self._read_available()
        if len(self._buffer) < 2:
            return None

        b0, b1 = self._buffer[0], self._buffer[1]
        opcode = b0 & 0x0F
        masked = (b1 & 0x80) != 0
        length = b1 & 0x7F
        offset = 2

        if length == 126:
            if len(self._buffer) < 4:
                return None
            length = ustruct.unpack(">H", self._buffer[2:4])[0]
            offset = 4
        elif length == 127:
            self._buffer = b""  # mensaje gigante no soportado; se descarta
            return None

        mask_key = b""
        if masked:
            if len(self._buffer) < offset + 4:
                return None
            mask_key = self._buffer[offset:offset + 4]
            offset += 4

        if len(self._buffer) < offset + length:
            return None

        payload = self._buffer[offset:offset + length]
        if masked:
            payload = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
        self._buffer = self._buffer[offset + length:]
        if not self._buffer:
            self._buffer = b""

        if opcode == 0x8:  # close
            self.close("opcode_0x8_close_frame")
            return None
        if opcode == 0x9:  # ping del servidor: responder pong sin riesgo de timeout
            self.pong(payload)
            return None
        if opcode == 0xA:  # pong, se ignora
            return None
        return (opcode, payload)
