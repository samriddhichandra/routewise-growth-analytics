CREATE TABLE orders (
    order_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    order_timestamp TIMESTAMP NOT NULL,
    city TEXT NOT NULL,
    acquisition_channel TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    distance_km NUMERIC(8,1) NOT NULL,
    order_value NUMERIC(12,2) NOT NULL,
    discount_amount NUMERIC(12,2) NOT NULL,
    order_status TEXT NOT NULL CHECK (order_status IN ('Completed','Cancelled','Abandoned')),
    gmv NUMERIC(12,2) NOT NULL,
    platform_revenue NUMERIC(12,2) NOT NULL,
    fulfillment_cost NUMERIC(12,2) NOT NULL,
    acquisition_cost NUMERIC(12,2) NOT NULL,
    order_date DATE NOT NULL
);

CREATE INDEX idx_orders_timestamp ON orders(order_timestamp);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_channel ON orders(acquisition_channel);
