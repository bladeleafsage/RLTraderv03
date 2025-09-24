from gymnasium.envs.registration import register

register(
    id="gymnasium_env/SingleSymbolMarket",
    entry_point="gymnasium_env.envs:SingleSymbolMarket",
)
