"""02.00C: practise debugging on a small shortage calculation.

Fixed version: available stock subtracts reserved units, so order 1058 is 5 short.
In the lecture, the bug was: return record["on_hand"] (reserved units ignored).
"""

# * One order line and its stock record, as plain dictionaries.
order_line = {"order_id": "1058", "sku": "BR-22", "warehouse": "EAST", "requested": 8}
stock = {"sku": "BR-22", "warehouse": "EAST", "on_hand": 5, "reserved": 2}


def available(record: dict) -> int:
    """Units free for new demand."""
    # * Reserved units are already promised to other orders, so subtract them.
    return record["on_hand"] - record["reserved"]


def shortage(line: dict, record: dict) -> int:
    """Units we can't cover; never below zero."""
    free = available(record)
    return max(0, line["requested"] - free)


if __name__ == "__main__":
    result = shortage(order_line, stock)
    print(f"Order {order_line['order_id']}: {result} short")  # expected: 5 short
