import dash_mantine_components as dmc

try:
    import my_config as config
except ImportError:
    import config

# The alert displayed when the requested data comes back empty. The message depends on the configured data source.
def empty_data_alert():
    if config.data_type == 'postgres':
        return dmc.Alert(
            "A connection could not be established to the database or the select query failed. "
            "Make sure your database crediental are corrently entered in config.py. "
            "Also ensure your database table is titled the same as the selected instrument "
            "and your columns are titled: date, open, high, low, close, volume.",
            title="Error Querying Database",
            color='red',
            withCloseButton=True
        )

    return dmc.Alert(
        "You have likely requested data too far in the past for your selected timeframe. "
        "For the yfinance API, 5m and 15m data is only available within the last 60 days. "
        "1h data is only available within the last 730 days. "
        "Alternatively, the yfinance API may be experiencing issues with its API keys currently. "
        "In this case, you should try again later.",
        title="Error Retrieving Financial Data",
        color='red',
        withCloseButton=True
    )

SMALLER_BACKTEST_HINT = "Try fewer windows, a shorter date range, a larger timeframe, or a narrower parameter range."

# The alert displayed when a backtest exceeds config.backtest_timeout.
def timeout_alert():
    return dmc.Alert(
        f"The backtest took longer than {config.backtest_timeout:g} seconds and was stopped. {SMALLER_BACKTEST_HINT}",
        title="Backtest Timed Out",
        color='red',
        withCloseButton=True
    )

# The alert displayed when a backtest process is killed, usually for running out of memory.
def out_of_memory_alert():
    return dmc.Alert(
        f"The backtest needed more memory than is available and was stopped. {SMALLER_BACKTEST_HINT}",
        title="Backtest Too Large",
        color='red',
        withCloseButton=True
    )

# The alert displayed when the cached backtest results for the session are no longer available.
def expired_results_alert():
    return dmc.Alert(
        "The results for this session have expired. Run the backtest again to view the detailed plots.",
        title="Results Expired",
        color='yellow',
        withCloseButton=True
    )
