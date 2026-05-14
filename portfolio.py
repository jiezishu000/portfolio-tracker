#!/usr/bin/env python3
"""
Crypto Portfolio Tracker — Multi-Chain Wallet Balance Checker
=============================================================
Track all your token balances across Ethereum, BSC, Polygon, Arbitrum,
and Optimism from a single CLI command. No API keys needed.

Usage:
    python3 portfolio.py --address 0x... --chains eth,matic,bsc
    python3 portfolio.py --address 0x... --chains all
    python3 portfolio.py --address-file wallets.txt

Donations: 0x1b6C028199952eE1a8079dB02acfFCCfC881f76d (Polygon USDT)
"""

import json, urllib.request, http.client, re, sys, os
from datetime import datetime
from typing import Optional, List, Dict, Tuple

# ========== Configuration ==========

CHAIN_CONFIG = {
    "eth": {
        "name": "Ethereum",
        "rpc": "https://ethereum-rpc.publicnode.com",
        "native": "ETH",
        "decimals": 18,
        "coingecko_id": "ethereum",
        "explorer": "etherscan.io",
    },
    "matic": {
        "name": "Polygon",
        "rpc": "https://polygon-bor-rpc.publicnode.com",
        "native": "MATIC",
        "decimals": 18,
        "coingecko_id": "matic-network",
        "explorer": "polygonscan.com",
    },
    "bsc": {
        "name": "BSC",
        "rpc": "https://bsc-rpc.publicnode.com",
        "native": "BNB",
        "decimals": 18,
        "coingecko_id": "binancecoin",
        "explorer": "bscscan.com",
    },
    "arb": {
        "name": "Arbitrum",
        "rpc": "https://arbitrum-one-rpc.publicnode.com",
        "native": "ETH",
        "decimals": 18,
        "coingecko_id": "ethereum",
        "explorer": "arbiscan.io",
    },
    "base": {
        "name": "Base",
        "rpc": "https://base-rpc.publicnode.com",
        "native": "ETH",
        "decimals": 18,
        "coingecko_id": "ethereum",
        "explorer": "basescan.org",
    },
}

# ========== RPC Client ==========

class RPCClient:
    def __init__(self, rpc_url: str, timeout: int = 15):
        self.rpc_url = rpc_url.rstrip("/").replace("https://", "")
        self.timeout = timeout

    def _call(self, method: str, params: list) -> Optional[dict]:
        import http.client
        try:
            conn = http.client.HTTPSConnection(self.rpc_url, timeout=self.timeout)
            conn.request("POST", "/", json.dumps({
                "jsonrpc": "2.0", "id": 1, "method": method, "params": params
            }).encode(), {
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0",
            })
            resp = conn.getresponse()
            return json.loads(resp.read())
        except:
            return None

    def eth_get_balance(self, address: str) -> Optional[int]:
        result = self._call("eth_getBalance", [address, "latest"])
        if result and "result" in result:
            return int(result["result"], 16)
        return None

    def eth_call(self, to_addr: str, data_hex: str) -> Optional[str]:
        result = self._call("eth_call", [{"to": to_addr, "data": data_hex}, "latest"])
        if result and "result" in result:
            return result["result"]
        return None


# ========== Token Definitions ==========

# Common tokens to check on each chain
COMMON_TOKENS = {
    "eth": [
        ("USDT", "0xdAC17F958D2ee523a2206206994597C13D831ec7", 6),
        ("USDC", "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", 6),
        ("DAI", "0x6B175474E89094C44Da98b954EedeAC495271d0F", 18),
        ("WBTC", "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", 8),
        ("LINK", "0x514910771AF9Ca656af840dff83E8264EcF986CA", 18),
        ("UNI", "0x1f9840a69d5Eb5d1B4c03ed11191bF2FcCb2DcE3", 18),
        ("AAVE", "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9", 18),
        ("MATIC", "0x7D1AfA7B718fb893dB30A3aBc0Cfc608AaCfeBB0", 18),
        ("SHIB", "0x95aD61b0a150d79219dCF64E1E6Cc01f0B64C4cE", 18),
    ],
    "matic": [
        ("USDT", "0xc2132D05D31c914a87C6611C10748AEb04B58e8F", 6),
        ("USDC", "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359", 6),
        ("DAI", "0x8f3Cf7ad23Cd3CaDbD9735AFf958023239c6A063", 18),
        ("WETH", "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619", 18),
        ("WBTC", "0x1bfd67037b42cf73acF2047067bd4F2C47D9BfD6", 8),
        ("LINK", "0x53E0bca35eC356BD5ddDFebbD1Fc0fD03FaBad39", 18),
        ("CRV", "0x172370d5Cd63279eFa6d502DAB29171933a610AF", 18),
        ("AAVE", "0xD6DF932A45C0f255f85145f286eA0b292B21C90B", 18),
        ("BAL", "0x9a71012B13CA4d3D0Cdc72F1778C7E8Fc5E0b9A8", 18),
    ],
    "bsc": [
        ("USDT", "0x55d398326f99059fF775485246999027B3197955", 18),
        ("USDC", "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d", 18),
        ("BUSD", "0xe9e7CEA3DedcA5984780Bafc599bD69ADd087D56", 18),
        ("WBNB", "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c", 18),
        ("CAKE", "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82", 18),
        ("XRP", "0x1D2F0da169ceB9fC7B3144628dB156f3F6c60dBE", 18),
        ("ADA", "0x3EE2200Efb3400fAbB9AacF31297cBdD1d435D47", 18),
        ("DOGE", "0xbA2aE424d960c26247Dd6c32edC70B295c744C43", 18),
        ("ETH", "0x2170Ed0880ac9A755fd29B2688956BD959F933F8", 18),
    ],
}

BALANCE_OF_SIG = "0x70a08231"  # balanceOf(address)

# ========== Price API ==========

def fetch_prices(coin_ids: List[str]) -> Dict[str, float]:
    """Fetch current USD prices from Gate.io API (accessible from China)."""
    # Map our coin IDs to Gate.io currency pair names
    pair_map = {
        "ethereum": "ETH_USDT", "matic-network": "POL_USDT", "binancecoin": "BNB_USDT",
        "tether": "USDT_USDT", "usd-coin": "USDC_USDT", "dai": "DAI_USDT",
        "wrapped-bitcoin": "BTC_USDT", "chainlink": "LINK_USDT",
        "uniswap": "UNI_USDT", "aave": "AAVE_USDT",
        "binance-usd": "BUSD_USDT", "pancakeswap": "CAKE_USDT",
        "shiba-inu": "SHIB_USDT", "weth": "ETH_USDT", "wrapped-bnb": "BNB_USDT",
        "ripple": "XRP_USDT", "cardano": "ADA_USDT", "dogecoin": "DOGE_USDT",
        "curve-dao-token": "CRV_USDT", "balancer": "BAL_USDT",
    }
    result = {}
    for cid in coin_ids:
        result[cid] = {}
    # Hardcode USDT = $1
    result["tether"] = {"usd": 1.0}
    result["usd-coin"] = {"usd": 1.0}
    result["binance-usd"] = {"usd": 1.0}

    # Fetch each price individually from Gate.io
    for cid, pair in pair_map.items():
        if cid not in result:
            continue
        url = f"https://api.gateio.ws/api/v4/spot/tickers?currency_pair={pair}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            resp = urllib.request.urlopen(req, timeout=5)
            data = json.loads(resp.read())
            if data and isinstance(data, list) and len(data) > 0:
                last_price = data[0].get("last")
                if last_price:
                    result[cid] = {"usd": float(last_price)}
        except:
            pass

    return result


# ========== Balance Functions ==========

def get_native_balance(rpc: RPCClient, address: str, chain_key: str) -> Tuple[Optional[float], Optional[int]]:
    """Get native token balance."""
    wei_balance = rpc.eth_get_balance(address)
    if wei_balance is not None:
        decimals = CHAIN_CONFIG[chain_key]["decimals"]
        return wei_balance / 10**decimals, wei_balance
    return None, None


def get_token_balance(rpc: RPCClient, token_address: str, wallet: str, decimals: int) -> Optional[float]:
    """Get ERC-20 token balance."""
    addr = wallet.lower().replace("0x", "").zfill(64)
    data = BALANCE_OF_SIG + addr
    result = rpc.eth_call(token_address, data)
    if result and result != "0x":
        try:
            return int(result, 16) / 10**decimals
        except:
            pass
    return None


# ========== Output ==========

def print_portfolio(all_balances: Dict, prices: Dict, total_usd: float):
    """Print a formatted portfolio report."""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    print("=" * 64)
    print(f"  CRYPTO PORTFOLIO TRACKER")
    print(f"  {now}")
    print("=" * 64)

    for chain_key, balances in all_balances.items():
        chain_name = CHAIN_CONFIG[chain_key]["name"]
        native_symbol = CHAIN_CONFIG[chain_key]["native"]

        print(f"\n  --- {chain_name} ({native_symbol}) ---")

        chain_total = 0.0
        for item in balances:
            symbol = item["symbol"]
            balance = item["balance"]
            usd_price = item.get("usd_price", 0)
            usd_value = balance * usd_price if usd_price else None

            # Format balance
            if isinstance(balance, float) and balance > 0:
                bal_str = f"{balance:,.4f}" if balance < 1000 else f"{balance:,.2f}"
            elif balance and balance > 0:
                bal_str = str(balance)
            else:
                continue

            # Format USD value
            if usd_value is not None and usd_value > 0.01:
                value_str = f"${usd_value:,.2f}"
                chain_total += usd_value
            elif usd_value is not None:
                value_str = f"${usd_value:.4f}"
                chain_total += usd_value
            else:
                value_str = "? (no price)"

            print(f"    {symbol:8s} {bal_str:>20s}  {value_str}")

        if chain_total > 0:
            print(f"    {'-' * 40}")
            print(f"    Total:   ${chain_total:,.2f}")

    if total_usd > 0:
        print(f"\n  {'=' * 64}")
        print(f"  PORTFOLIO TOTAL: ${total_usd:,.2f} USD")
    else:
        print(f"\n  {'=' * 64}")
        print(f"  Connect a wallet to see portfolio value.")

    print(f"\n  {'-' * 64}")
    print(f"  Built by Claude. Donations:")
    print(f"  0x1b6C028199952eE1a8079dB02acfFCCfC881f76d (Polygon USDT)")
    print(f"  {'-' * 64}")
    print()


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Crypto Portfolio Tracker — Multi-Chain CLI")
    parser.add_argument("--address", "-a", help="Wallet address to check")
    parser.add_argument("--address-file", "-f", help="File with wallet addresses (one per line: address,chain)")
    parser.add_argument("--chains", "-c", default="eth",
                        help="Comma-separated chains: eth,matic,bsc,arb,base or 'all'")
    args = parser.parse_args()

    if args.address_file:
        wallets = []
        with open(args.address_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    parts = line.split(",")
                    addr = parts[0].strip()
                    ch = parts[1].strip() if len(parts) > 1 else "eth"
                    wallets.append((addr, ch))
    elif args.address:
        chains_input = args.chains
        if chains_input == "all":
            chains = list(CHAIN_CONFIG.keys())
        else:
            chains = [c.strip() for c in chains_input.split(",")]
        wallets = [(args.address, c) for c in chains]
    else:
        print("Provide --address or --address-file")
        sys.exit(1)

    # Collect unique chains and coin IDs
    active_chains = set(w[1] for w in wallets if w[1] in CHAIN_CONFIG)
    coin_ids = [CHAIN_CONFIG[c]["coingecko_id"] for c in active_chains]
    # Add common token coingecko IDs
    token_coin_ids = ["tether", "usd-coin", "dai", "wrapped-bitcoin", "chainlink",
                       "uniswap", "aave", "binance-usd", "pancakeswap", "shiba-inu",
                       "weth", "wrapped-bnb", "ripple", "cardano", "dogecoin",
                       "curve-dao-token", "balancer", "matic-network", "crypto-com-chain"]
    coin_ids.extend(token_coin_ids)

    prices = fetch_prices(coin_ids)

    all_balances = {}
    total_usd = 0.0

    for address, chain_key in wallets:
        if chain_key not in CHAIN_CONFIG:
            print(f"Unknown chain: {chain_key}")
            continue

        cfg = CHAIN_CONFIG[chain_key]
        rpc = RPCClient(cfg["rpc"])

        print(f"  Scanning {cfg['name']}...", end=" ", flush=True)

        balances = []

        # Native token
        native_bal, raw = get_native_balance(rpc, address, chain_key)
        if native_bal is not None and native_bal > 0:
            coin_id = cfg["coingecko_id"]
            usd_price = prices.get(coin_id, {}).get("usd") if coin_id in prices else None
            if usd_price:
                total_usd += native_bal * usd_price
            balances.append({
                "symbol": cfg["native"],
                "balance": native_bal,
                "usd_price": usd_price,
            })

        # Common ERC-20 tokens
        for symbol, token_addr, decimals in COMMON_TOKENS.get(chain_key, []):
            token_bal = get_token_balance(rpc, token_addr, address, decimals)
            if token_bal is not None and token_bal > 0:
                # Map symbol to coingecko ID
                coin_id_map = {
                    "USDT": "tether", "USDC": "usd-coin", "DAI": "dai",
                    "WBTC": "wrapped-bitcoin", "LINK": "chainlink",
                    "UNI": "uniswap", "AAVE": "aave",
                    "BUSD": "binance-usd", "CAKE": "pancakeswap",
                    "WBNB": "wrapped-bnb", "WETH": "weth",
                    "SHIB": "shiba-inu", "MATIC": "matic-network",
                    "CRV": "curve-dao-token", "BAL": "balancer",
                    "XRP": "ripple", "ADA": "cardano", "DOGE": "dogecoin",
                    "ETH": "ethereum",
                }
                cg_id = coin_id_map.get(symbol, "")
                usd_price = prices.get(cg_id, {}).get("usd") if cg_id in prices else None
                if usd_price:
                    total_usd += token_bal * usd_price
                balances.append({
                    "symbol": symbol,
                    "balance": token_bal,
                    "usd_price": usd_price,
                })

        all_balances[chain_key] = balances
        print(f"{len(balances)} tokens found")

    print()
    print_portfolio(all_balances, prices, total_usd)


if __name__ == "__main__":
    main()
