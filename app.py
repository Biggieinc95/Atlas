if st.button("Run Market Scan", type="primary"):

    st.subheader("Market Scanner")
    results = []

    with st.spinner("Scanning market..."):

        for symbol in WATCHLIST:

            try:
                result = analyze_symbol(symbol)

                indicators = result.get("indicators", {})

                if not indicators:
                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": result.get("signal", "NO DATA"),
                        "Details": "No usable indicators returned"
                    })
                    continue

                price = indicators.get("price")
                sma20 = indicators.get("sma20")
                sma50 = indicators.get("sma50")
                rsi = indicators.get("rsi")

                if None in (price, sma20, sma50, rsi):
                    signal = "INCOMPLETE DATA"
                elif sma20 > sma50 and rsi < 70:
                    signal = "BULLISH"
                elif sma20 < sma50 and rsi > 30:
                    signal = "BEARISH"
                else:
                    signal = "NEUTRAL"

                results.append({
                    "Symbol": symbol,
                    "Price": price,
                    "SMA 20": sma20,
                    "SMA 50": sma50,
                    "RSI": rsi,
                    "Signal": signal,
                    "Details": "Analysis complete"
                })

            except Exception as e:

                results.append({
                    "Symbol": symbol,
                    "Price": "N/A",
                    "SMA 20": "N/A",
                    "SMA 50": "N/A",
                    "RSI": "N/A",
                    "Signal": "ERROR",
                    "Details": str(e)
                })

    if results:

        st.success("Market scan completed.")

        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Scan Diagnostics")

        for result in results:
            if result["Signal"] in [
                "ERROR",
                "INCOMPLETE DATA",
                "NO_DATA"
            ]:
                st.warning(
                    f"{result['Symbol']}: {result['Details']}"
                )