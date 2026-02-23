from services.calculations import (
    calculate_discount_rate,
    calculate_shipping_cost,
    calculate_subtotal_amount,
    calculate_total,
    get_tax_rate_for_region,
)

def add_tag_to_order(order, tag):
    if "tags" not in order:
        order["tags"] = []

    order["tags"].append(tag)

# def build_processed_order(order):
#     subtotal = calculate_subtotal_amount(order["items"])
#     discount_rate = calculate_discount_rate(order.get("is_vip", False), subtotal)
#     shipping_cost = calculate_shipping_cost(order.get("region", ""), subtotal)
#     tax_rate = get_tax_rate_for_region(order.get("region", ""))
#     total = calculate_total(subtotal, discount_rate, tax_rate, shipping_cost)

def build_processed_order(order):
    subtotal = calculate_subtotal_amount(order.get("items", []))
    
    # Tikriname ar užsakymas galiojantis subtotal > 0
    if subtotal <= 0:
        add_tag_to_order(order, "INVALID-EMPTY")
        return None

    # Žymų pridėjimas VIP pagal reikalavimus
    if order.get("is_vip"):
        add_tag_to_order(order, "VIP")
    
    region = order.get("region", "")
    if region == "EU":
        add_tag_to_order(order, "EU-CUSTOMER")

    discount_rate = calculate_discount_rate(order.get("is_vip", False), subtotal)
    shipping_cost = calculate_shipping_cost(region, subtotal)
    tax_rate = get_tax_rate_for_region(region)
    total = calculate_total(subtotal, discount_rate, tax_rate, shipping_cost)
    

    return {
        "order_id": int(order["order_id"]),
        "customer_name": str(order.get("customer_name", "")),
        "region": str(order.get("region", "")),
        "subtotal_amount": float(subtotal),
        "discount_rate": float(discount_rate),
        "shipping_cost": float(shipping_cost),
        "tax_rate": float(tax_rate),
        "total_amount": float(total),
        "tags": list(order.get("tags", [])),
    }

# def process_all_orders(orders):
#     processed = []
#     stats = {
#         "original_orders_count": len(orders),
#         "processed_orders_count": 0,
#         "reviewed_item_lines": 0,
#     }

#     for order in orders:
#         if "order_id" not in order and "items" not in order:
#             continue

#         items = order.get("items", [])

#         stats["reviewed_item_lines"] += 1

#         if order.get("is_vip") is True:
#             add_tag_to_order(order, "VIP")

#         if str(order.get("region", "")).upper() == "EUR":
#             add_tag_to_order(order, "EU-CUSTOMER")

#         subtotal = calculate_subtotal_amount(items)
#         if subtotal == 0:
#             add_tag_to_order(order, "INVALID-EMPTY")

#         po = build_processed_order(order)
#         processed.append(po)

#     stats["processed_orders_count"] = len(processed)
#     return processed, stats



def process_all_orders(orders):
    processed = []
    stats = {
        "original_orders_count": len(orders),
        "processed_orders_count": 0,
        "reviewed_item_lines": 0,
    }

    for order in orders:
        # jei truksta order_id arba items praleidžiame
        if "order_id" not in order or "items" not in order:
            continue

        items = order.get("items", [])
        # pridedame visu prekiu eilučiu skaičiu o ne po 1
        stats["reviewed_item_lines"] += len(items)

        if order.get("is_vip") is True:
            add_tag_to_order(order, "VIP")

        # Regiono tikrinimas reikalavimuose Europos Sajunga
        region = str(order.get("region", "")).upper()
        if region == "EU":
            add_tag_to_order(order, "EU-CUSTOMER")

        subtotal = calculate_subtotal_amount(items)
        
        # Jei subtotal 0 pridedame žyma ir neitraukime i rezultatus
        if subtotal <= 0:
            add_tag_to_order(order, "INVALID-EMPTY")
            continue

        po = build_processed_order(order)
        processed.append(po)

    stats["processed_orders_count"] = len(processed)
    return processed, stats

