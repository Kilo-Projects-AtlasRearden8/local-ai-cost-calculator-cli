"""Core cost math for local AI hardware versus cloud API pricing.

All functions are pure and return plain floats. No secrets, no network,
no API keys. Money is in US dollars; energy in kilowatt-hours.
"""

HOURS_PER_YEAR = 365.0 * 24.0
TOKENS_PER_MILLION = 1_000_000.0


def local_hourly_cost(gpu_cost_usd: float, lifetime_years: float, watts: float,
                      electricity_usd_per_kwh: float) -> float:
    """Dollar cost per hour of running one GPU.

    Combines straight-line hardware amortization with electricity cost.
    """
    if lifetime_years <= 0:
        raise ValueError("lifetime_years must be positive")
    if watts < 0:
        raise ValueError("watts cannot be negative")
    if electricity_usd_per_kwh < 0:
        raise ValueError("electricity_usd_per_kwh cannot be negative")
    if gpu_cost_usd < 0:
        raise ValueError("gpu_cost_usd cannot be negative")

    hardware_per_hour = gpu_cost_usd / HOURS_PER_YEAR / lifetime_years
    electricity_per_hour = (watts / 1000.0) * electricity_usd_per_kwh
    return hardware_per_hour + electricity_per_hour


def local_cost_per_token(gpu_cost_usd: float, lifetime_years: float, watts: float,
                         electricity_usd_per_kwh: float, tokens_per_second: float) -> float:
    """Dollar cost per token when running a model locally."""
    if tokens_per_second <= 0:
        raise ValueError("tokens_per_second must be positive")
    per_hour = local_hourly_cost(gpu_cost_usd, lifetime_years, watts,
                                 electricity_usd_per_kwh)
    tokens_per_hour = tokens_per_second * 3600.0
    return per_hour / tokens_per_hour


def cloud_cost_per_token(price_usd_per_1m_tokens: float) -> float:
    """Dollar cost per token from a cloud API price per 1M tokens."""
    if price_usd_per_1m_tokens < 0:
        raise ValueError("price_usd_per_1m_tokens cannot be negative")
    return price_usd_per_1m_tokens / TOKENS_PER_MILLION


def local_cost_for_tokens(gpu_cost_usd: float, lifetime_years: float, watts: float,
                          electricity_usd_per_kwh: float,
                          tokens_per_second: float, token_count: int) -> float:
    """Total local dollar cost for a given number of tokens."""
    if token_count < 0:
        raise ValueError("token_count cannot be negative")
    return local_cost_per_token(gpu_cost_usd, lifetime_years, watts,
                                electricity_usd_per_kwh, tokens_per_second) * token_count


def cloud_cost_for_tokens(price_usd_per_1m_tokens: float, token_count: int) -> float:
    """Total cloud dollar cost for a given number of tokens."""
    if token_count < 0:
        raise ValueError("token_count cannot be negative")
    return cloud_cost_per_token(price_usd_per_1m_tokens) * token_count


def compare(gpu_cost_usd: float, lifetime_years: float, watts: float,
            electricity_usd_per_kwh: float, tokens_per_second: float,
            price_usd_per_1m_tokens: float, token_count: int) -> dict:
    """Compare local vs cloud cost and return a result dictionary."""
    local_per_token = local_cost_per_token(gpu_cost_usd, lifetime_years, watts,
                                           electricity_usd_per_kwh,
                                           tokens_per_second)
    cloud_per_token = cloud_cost_per_token(price_usd_per_1m_tokens)
    local_total = local_cost_for_tokens(gpu_cost_usd, lifetime_years, watts,
                                        electricity_usd_per_kwh,
                                        tokens_per_second, token_count)
    cloud_total = cloud_cost_for_tokens(price_usd_per_1m_tokens, token_count)
    savings_usd = cloud_total - local_total
    cheaper = "local" if local_total < cloud_total else "cloud"
    per_token_cheaper = "local" if local_per_token < cloud_per_token else "cloud"

    return {
        "local_cost_per_token": local_per_token,
        "cloud_cost_per_token": cloud_per_token,
        "local_cost_usd": local_total,
        "cloud_cost_usd": cloud_total,
        "token_count": token_count,
        "savings_usd": savings_usd,
        "cheaper": cheaper,
        "per_token_cheaper": per_token_cheaper,
        "local_hourly_cost_usd": local_hourly_cost(gpu_cost_usd, lifetime_years, watts,
                                                   electricity_usd_per_kwh),
    }
