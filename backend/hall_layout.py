def create_hall_with_seats(hall_model, seat_model, venue, hall_cfg):
    step_x, step_y = 36, 38
    aisle_gap, sector_gap = 26, 30
    canvas_width = 860

    hall = hall_model.objects.create(
        venue=venue,
        name=hall_cfg["hall_name"],
        width=canvas_width,
        height=600,
        stage_label="СЦЕНА",
    )

    wheelchair_sector = next(
        (s["name"] for s in hall_cfg["sectors"] if not s.get("vip_all")),
        None,
    )

    seats = []
    current_y = 95

    for sec in hall_cfg["sectors"]:
        cols = sec["cols"]
        vip_all = sec.get("vip_all", False)
        vip_rows = sec.get("vip_rows", set())
        vip_center_rows = sec.get("vip_center_rows", set())

        has_aisle = cols >= 12
        row_width = (cols - 1) * step_x + (aisle_gap if has_aisle else 0)
        start_x = (canvas_width - row_width) // 2

        for row_num in range(1, sec["rows"] + 1):
            is_wheelchair_row = (
                sec["name"] == wheelchair_sector and row_num == sec["rows"]
            )
            for col_num in range(1, cols + 1):
                x = start_x + (col_num - 1) * step_x
                if has_aisle and col_num > cols // 2:
                    x += aisle_gap

                category = "standard"
                if is_wheelchair_row and col_num in (1, cols):
                    category = "wheelchair"
                elif vip_all or row_num in vip_rows:
                    category = "vip"
                elif row_num in vip_center_rows and (
                    cols // 4 < col_num <= cols - cols // 4
                ):
                    category = "vip"

                seats.append(
                    seat_model(
                        hall=hall,
                        sector=sec["name"],
                        row=row_num,
                        number=col_num,
                        x=x,
                        y=current_y,
                        category=category,
                    )
                )
            current_y += step_y
        current_y += sector_gap

    hall.height = current_y + 30
    hall.save(update_fields=["height"])
    seat_model.objects.bulk_create(seats)
    return hall
