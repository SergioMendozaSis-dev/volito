-- Add the MAX4466 ambient-noise level to an already initialized local database.
ALTER TABLE iot_measurements
    DROP CONSTRAINT IF EXISTS iot_measurements_metric_check;
ALTER TABLE iot_measurements
    ADD CONSTRAINT iot_measurements_metric_check
    CHECK (metric IN ('temperature', 'wifi_rssi', 'free_heap', 'audio_peak', 'ambient_noise'));

ALTER TABLE iot_measurements
    DROP CONSTRAINT IF EXISTS iot_measurements_check;
ALTER TABLE iot_measurements
    ADD CONSTRAINT iot_measurements_check
    CHECK (
        (metric = 'temperature' AND unit = 'C' AND value BETWEEN -40 AND 125) OR
        (metric = 'wifi_rssi' AND unit = 'dBm' AND value BETWEEN -127 AND 0) OR
        (metric = 'free_heap' AND unit = 'bytes' AND value BETWEEN 0 AND 4294967295) OR
        (metric = 'audio_peak' AND unit = 'level' AND value BETWEEN 0 AND 65535) OR
        (metric = 'ambient_noise' AND unit = 'adc' AND value BETWEEN 0 AND 65535)
    );
