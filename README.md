record = ProductionData(
        date = datetime.today(),
        line = "Tablet",
        turnout = "",
        start_prep = "",
        stop_clean = "",
        power_outage = "",
        remarks = ""
    )

record = ProductionData(
        date = datetime.today(),
        line = "Tablet",
        turnout = "",
        start_prep = "",
        stop_clean = time(0, 40),
        power_outage = "",
        remarks = "okay Omo eh"
    )

    record = ProductionData(
        date = datetime.today(),
        line = "Tablet",
        turnout = "",
        start_prep = time(1, 30),
        stop_clean = time(0, 40),
        power_outage = timedelta(minutes=5) * 50,
        remarks = "okay Omo eh"
    )