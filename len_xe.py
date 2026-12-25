def boarding_order(app, counter):
    # Trộn hai list (giờ đặt, mã vé) đã xếp theo giờ; trả list mã vé.
    # Cùng giờ đặt thì vé bán qua ứng dụng lên xe trước.
    result = []
    i = 0
    j = 0
    while i < len(app) and j < len(counter):
        if app[i][0] <= counter[j][0]:
            result.append(app[i][1])
            i += 1
        else:
            result.append(counter[j][1])
            j += 1
    while i < len(app):
        result.append(app[i][1])
        i += 1
    while j < len(counter):
        result.append(counter[j][1])
        j += 1
    return result


if __name__ == "__main__":
    # (giờ đặt vé, mã vé), mỗi nguồn đã xếp theo giờ đặt
    app = [("07:05", "V512"), ("07:20", "V430"), ("08:00", "V601")]
    counter = [("07:05", "V108"), ("07:40", "V220"), ("09:10", "V305")]
    order = boarding_order(app, counter)
    print("Thứ tự lên xe:", ", ".join(order))
    print("Số khách:", len(order))
    print("Vé bán qua ứng dụng:", len(app), "| Vé bán tại quầy:", len(counter))
