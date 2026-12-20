-- * The stock of one product in one warehouse. Available = on_hand - reserved.
SELECT on_hand, reserved
FROM inventory_records
WHERE sku = %s AND warehouse_id = %s;
