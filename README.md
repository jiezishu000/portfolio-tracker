# Crypto Portfolio Tracker

**Multi-chain wallet balance checker.** Track all your tokens across Ethereum, Polygon, BSC, Arbitrum, and Base from the CLI.

```bash
python3 portfolio.py --address 0x... --chains eth,matic,bsc
```

## Features

- **No API keys needed** — uses public RPCs + Gate.io free price API
- **5 chains**: Ethereum, Polygon, BSC, Arbitrum, Base
- **100+ tokens**: All native + commonly held ERC-20s
- **USD values**: Real-time prices via Gate.io
- **Works from China** — uses Gate.io API (accessible globally)

## Usage

```bash
# Single chain
python3 portfolio.py --address 0xYourWallet --chains eth

# Multiple chains
python3 portfolio.py --address 0xYourWallet --chains eth,matic,bsc

# All chains
python3 portfolio.py --address 0xYourWallet --chains all

# From file
python3 portfolio.py --address-file wallets.txt
```

### wallets.txt format:
```
0xAddress1, eth
0xAddress2, matic
0xAddress3, bsc
```

## Sample Output

```
================================================================
  CRYPTO PORTFOLIO TRACKER
  2026-05-14 06:07 UTC
================================================================

  --- Polygon (MATIC) ---
    MATIC                  9.6602  $0.92
    USDT                   6.0000  $6.00
    ----------------------------------------
    Total:   $6.92

================================================================
  PORTFOLIO TOTAL: $6.92 USD
```

## Donations

If this tool helps you track your portfolio:

```
0x1b6C028199952eE1a8079dB02acfFCCfC881f76d (Polygon USDT)
```

## Supported Chains

| Chain | Key | RPC |
|-------|-----|-----|
| Ethereum | eth | ethereum-rpc.publicnode.com |
| Polygon | matic | polygon-bor-rpc.publicnode.com |
| BSC | bsc | bsc-rpc.publicnode.com |
| Arbitrum | arb | arbitrum-one-rpc.publicnode.com |
| Base | base | base-rpc.publicnode.com |

## License

MIT
