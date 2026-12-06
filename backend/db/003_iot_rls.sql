-- Row-level security for IoT data.
-- The API sets volito.device_id only after authenticating the device token.
-- The node role can write only rows matching that device; dashboard access is read-only.

ALTER TABLE iot_devices ENABLE ROW LEVEL SECURITY;
ALTER TABLE iot_devices FORCE ROW LEVEL SECURITY;
ALTER TABLE iot_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE iot_events FORCE ROW LEVEL SECURITY;
ALTER TABLE iot_measurements ENABLE ROW LEVEL SECURITY;
ALTER TABLE iot_measurements FORCE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS iot_node_device_scope ON iot_devices;
CREATE POLICY iot_node_device_scope
    ON iot_devices
    FOR ALL
    TO volito_iot_node
    USING (device_id = NULLIF(current_setting('volito.device_id', true), ''))
    WITH CHECK (device_id = NULLIF(current_setting('volito.device_id', true), ''));

DROP POLICY IF EXISTS iot_node_events_insert ON iot_events;
CREATE POLICY iot_node_events_insert
    ON iot_events
    FOR INSERT
    TO volito_iot_node
    WITH CHECK (device_id = NULLIF(current_setting('volito.device_id', true), ''));

DROP POLICY IF EXISTS iot_node_measurements_insert ON iot_measurements;
CREATE POLICY iot_node_measurements_insert
    ON iot_measurements
    FOR INSERT
    TO volito_iot_node
    WITH CHECK (device_id = NULLIF(current_setting('volito.device_id', true), ''));

DROP POLICY IF EXISTS iot_dashboard_devices_read ON iot_devices;
CREATE POLICY iot_dashboard_devices_read
    ON iot_devices
    FOR SELECT
    TO volito_iot_dashboard
    USING (true);

DROP POLICY IF EXISTS iot_dashboard_events_read ON iot_events;
CREATE POLICY iot_dashboard_events_read
    ON iot_events
    FOR SELECT
    TO volito_iot_dashboard
    USING (true);

DROP POLICY IF EXISTS iot_dashboard_measurements_read ON iot_measurements;
CREATE POLICY iot_dashboard_measurements_read
    ON iot_measurements
    FOR SELECT
    TO volito_iot_dashboard
    USING (true);
