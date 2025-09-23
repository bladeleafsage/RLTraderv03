from gymnasium.envs.registration import register

register(
    id="gymnasium_env SingleSymbolMarket/GridWorld-v0",
    entry_point="gymnasium_env SingleSymbolMarket.envs:GridWorldEnv",
)
