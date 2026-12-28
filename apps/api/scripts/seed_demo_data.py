"""Seed idempotent demo data for the course deployment.

The script expects an existing administrator account (created by the startup
guide) and an empty ``news_items`` table.  It intentionally does not create
users or reset existing research data.

Run inside the API container after migrations and administrator setup:

    docker compose run --rm api python scripts/seed_demo_data.py
"""

from __future__ import annotations

import hashlib
import math
import os
import sys
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1]
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from sqlalchemy import func, select

from app.auth.models import User
from app.database import SessionLocal
from app.models import (
    BacktestRun,
    EventTag,
    MarketBar,
    NewsItem,
    NewsSource,
    PaperOrder,
    PaperPosition,
    ResearchNote,
    RiskEvent,
    SentimentScore,
    Signal,
    StrategyRun,
)


NOW = datetime.now(UTC)


def ago(minutes: int) -> datetime:
    return NOW - timedelta(minutes=minutes)


def title_hash(title: str) -> str:
    return hashlib.sha256(title.encode("utf-8")).hexdigest()


def seed_market_bars(session) -> int:
    """Fill the 1h XAUUSD series needed by the backtest form.

    The worker normally produces these bars.  A deployed demo must still be
    able to create a backtest when an external market-data provider is down.
    Only missing bar timestamps are inserted, so the script is safe to rerun.
    """
    symbol = "XAUUSD"
    timeframe = "1h"
    start = datetime(2026, 10, 1, tzinfo=UTC)
    end = NOW.replace(minute=0, second=0, microsecond=0)
    existing = set(
        session.scalars(
            select(MarketBar.bar_time).where(
                MarketBar.symbol == symbol,
                MarketBar.timeframe == timeframe,
                MarketBar.bar_time >= start,
                MarketBar.bar_time <= end,
            )
        )
    )
    previous_close = Decimal("2635.0000")
    added = 0
    bar_time = start
    index = 0
    while bar_time <= end:
        if bar_time not in existing:
            wave = Decimal(str(round(15 * math.sin(index / 12) + 4 * math.sin(index / 5), 4)))
            close = (previous_close + wave * Decimal("0.15") + Decimal("0.02")).quantize(Decimal("0.01"))
            open_price = previous_close
            session.add(
                MarketBar(
                    symbol=symbol,
                    timeframe=timeframe,
                    bar_time=bar_time,
                    open=open_price,
                    high=max(open_price, close) + Decimal("0.80"),
                    low=min(open_price, close) - Decimal("0.80"),
                    close=close,
                    volume=Decimal("120.00000000"),
                    data_source="demo",
                )
            )
            added += 1
            previous_close = close
        bar_time += timedelta(hours=1)
        index += 1
    return added


def main() -> None:
    author_username = os.getenv("DEMO_AUTHOR_USERNAME", "admin")
    with SessionLocal.begin() as session:
        author = session.scalar(select(User).where(User.username == author_username))
        if author is None:
            raise SystemExit(
                f"Demo author '{author_username}' not found. Create the administrator first."
            )

        bars_added = seed_market_bars(session)
        existing_news = session.scalar(select(func.count()).select_from(NewsItem)) or 0
        if existing_news:
            print(f"demo news already present; added {bars_added} missing market bars")
            return

        source = NewsSource(
            name="Reuters RSS",
            source_type="rss",
            url="https://feeds.reuters.com/reuters/businessNews",
            is_active=True,
        )
        source2 = NewsSource(
            name="Mining.com Gold RSS",
            source_type="rss",
            url="https://www.mining.com/commodity/gold/feed/",
            is_active=True,
        )
        strategy = session.scalar(
            select(StrategyRun)
            .where(StrategyRun.strategy_name == "macro_sentiment_v2")
            .order_by(StrategyRun.created_at.asc())
        )
        if strategy is None:
            strategy = StrategyRun(
                strategy_name="macro_sentiment_v2",
                version="2.0.0",
                parameters={
                    "lookback_hours": 24,
                    "positive_sentiment_threshold": "0.3000",
                    "negative_sentiment_threshold": "-0.3000",
                    "risk": {
                        "max_drawdown_limit": "-0.1500",
                        "max_open_positions": 10,
                        "max_position_value": "0.5000",
                        "max_total_exposure": "0.9000",
                    },
                    "paper": {"initial_capital": "10000.00", "order_quantity": "1.2500"},
                },
                description="Demo strategy with balanced research thresholds.",
                is_active=True,
            )
            session.add(strategy)
        session.add_all([source, source2])
        session.flush()

        news_specs = [
            {
                "source": source,
                "title": "美联储会议纪要释放鸽派信号，现货黄金突破 2650 美元",
                "summary": "多位官员认为通胀回落路径更加明确，市场对明年降息的定价升温，美元指数走弱。",
                "score": ("positive", "0.7820"),
                "published_at": ago(18),
                "tags": [("monetary_policy", "fed_rate_cut", "0.9200"), ("monetary_policy", "dovish_fed", "0.8100")],
            },
            {
                "source": source,
                "title": "美国 11 月 CPI 同比上涨 2.6%，核心通胀黏性仍存",
                "summary": "数据符合预期但服务业价格压力未完全缓解，金价短线震荡。",
                "score": ("neutral", "0.0410"),
                "published_at": ago(75),
                "tags": [("economic_data", "cpi_print", "0.8600")],
            },
            {
                "source": source2,
                "title": "中东局势升级推升避险需求，金价获得买盘支撑",
                "summary": "地缘政治风险升温，投资者增加黄金配置，但美元同步走强限制上行空间。",
                "score": ("positive", "0.6130"),
                "published_at": ago(140),
                "tags": [("geopolitical", "war_escalation", "0.8800")],
            },
            {
                "source": source,
                "title": "美元指数反弹至 107 上方，黄金短线承压回落",
                "summary": "美债收益率上行削弱无息资产吸引力，黄金在 2630 美元附近寻找支撑。",
                "score": ("negative", "-0.5240"),
                "published_at": ago(210),
                "tags": [("economic_data", "strong_dollar", "0.7900")],
            },
        ]
        for spec in news_specs:
            item = NewsItem(
                source=spec["source"],
                title=spec["title"],
                summary=spec["summary"],
                content=spec["summary"],
                url="https://example.com/gold-demo",
                author="Demo Desk",
                published_at=spec["published_at"],
                title_hash=title_hash(spec["title"]),
                language="zh",
                status="analyzed",
            )
            session.add(item)
            session.flush()
            label, score = spec["score"]
            session.add(
                SentimentScore(
                    news_item=item,
                    analyzer_type="rule_based",
                    sentiment=label,
                    score=Decimal(score),
                    confidence=Decimal("0.8600"),
                    reasoning="Demo sentiment analysis.",
                    metadata_json={"demo": True},
                    created_at=spec["published_at"],
                )
            )
            for tag_type, tag_value, relevance in spec["tags"]:
                session.add(
                    EventTag(
                        news_item=item,
                        tag_type=tag_type,
                        tag_value=tag_value,
                        relevance_score=Decimal(relevance),
                        metadata_json={"demo": True},
                    )
                )

        signal_specs = [
            ("BUY", "0.8200", "0.7400", "2648.3500", ago(12), "4h 平均情绪分上升，正面新闻占比提高；宏观因子动量转正。"),
            ("SELL", "0.6100", "0.5800", "2656.8000", ago(70), "美元指数快速反弹，新闻情绪边际转弱，短线出现降温信号。"),
            ("HOLD", "0.3400", "0.4900", "2639.1000", ago(190), "正负情绪互相抵消，特征强度不足，维持观望。"),
        ]
        signals: list[Signal] = []
        for direction, strength, confidence, price, signal_time, reasoning in signal_specs:
            signal = Signal(
                strategy_run=strategy,
                symbol="XAUUSD",
                signal_time=signal_time,
                direction=direction,
                strength=Decimal(strength),
                confidence=Decimal(confidence),
                price_at_signal=Decimal(price),
                features_used={"sentiment_mean": "0.2280", "demo": True},
                reasoning=reasoning,
                source_type="live",
                created_at=signal_time,
            )
            session.add(signal)
            signals.append(signal)
        session.flush()

        for title, content in [
            ("12 月议息会议后的黄金情绪复盘", "会议纪要偏鸽，美元走弱与风险偏好回升同时出现。\n\n观察：正面新闻占比上升，但金价上方 2660 附近仍有卖压。下一步重点跟踪核心 PCE 与实际利率变化。"),
            ("本轮回测参数假设", "策略运行使用 macro_sentiment_v2，初始资金 10000，滑点 5 bps，手续费 2 bps。\n\n风险：样本区间内单边行情占比高，结果可能高估趋势策略表现。"),
        ]:
            session.add(
                ResearchNote(
                    title=title,
                    content=content,
                    created_by=author.id,
                    created_at=ago(40),
                    updated_at=ago(25),
                )
            )

        order = PaperOrder(
            signal_id=signals[0].id,
            symbol="XAUUSD",
            side="BUY",
            order_type="market",
            quantity=Decimal("1.2500"),
            price=Decimal("2642.4000"),
            stop_loss=Decimal("2628.0000"),
            take_profit=Decimal("2672.0000"),
            slippage=Decimal("0.2000"),
            commission=Decimal("0.6600"),
            status="filled",
            filled_at=ago(95),
            created_at=ago(96),
        )
        session.add(order)
        session.flush()
        session.add(
            PaperPosition(
                symbol="XAUUSD",
                side="LONG",
                quantity=Decimal("1.2500"),
                entry_price=Decimal("2642.4000"),
                current_price=Decimal("2651.6200"),
                stop_loss=Decimal("2628.0000"),
                take_profit=Decimal("2672.0000"),
                trailing_stop_distance=Decimal("12.0000"),
                trailing_stop_price=Decimal("2639.6200"),
                unrealized_pnl=Decimal("11.5250"),
                realized_pnl=Decimal("0.0000"),
                status="open",
                opened_at=ago(95),
                entry_order_id=order.id,
                created_at=ago(95),
                updated_at=ago(12),
            )
        )
        session.add(
            PaperOrder(
                signal_id=signals[1].id,
                symbol="XAUUSD",
                side="SELL",
                order_type="market",
                quantity=Decimal("1.1000"),
                slippage=Decimal("0"),
                commission=Decimal("0"),
                status="rejected",
                reject_reason="当前持仓数量已达到风控上限",
                created_at=ago(70),
            )
        )
        session.add_all(
            [
                RiskEvent(
                    event_type="position_limit",
                    severity="medium",
                    trigger_value=Decimal("1.0000"),
                    threshold_value=Decimal("10.0000"),
                    action_taken="allow",
                    description="当前持仓数量 1 笔，低于配置上限 10 笔。",
                    metadata_json={"demo": True},
                    created_at=ago(95),
                ),
                RiskEvent(
                    event_type="max_drawdown",
                    severity="low",
                    trigger_value=Decimal("0.0340"),
                    threshold_value=Decimal("-0.1500"),
                    action_taken="allow",
                    description="当前回撤处于安全区间。",
                    metadata_json={"demo": True},
                    created_at=ago(240),
                ),
            ]
        )
        session.add(
            BacktestRun(
                strategy_run_id=strategy.id,
                start_date=date(2026, 10, 1),
                end_date=date(2026, 12, 20),
                initial_capital=Decimal("10000.00"),
                final_capital=Decimal("10736.40"),
                total_return=Decimal("0.073600"),
                max_drawdown=Decimal("-0.041800"),
                sharpe_ratio=Decimal("1.284000"),
                win_rate=Decimal("0.5650"),
                total_trades=1,
                status="completed",
                result_detail={
                    "equity_curve": [
                        [ago(600).isoformat().replace("+00:00", "Z"), "10000.00"],
                        [ago(500).isoformat().replace("+00:00", "Z"), "10280.50"],
                        [ago(400).isoformat().replace("+00:00", "Z"), "10490.20"],
                        [ago(300).isoformat().replace("+00:00", "Z"), "10610.10"],
                        [ago(200).isoformat().replace("+00:00", "Z"), "10736.40"],
                    ],
                    "trade_log": [
                        {
                            "side": "LONG",
                            "entry_time": ago(600).isoformat().replace("+00:00", "Z"),
                            "exit_time": ago(560).isoformat().replace("+00:00", "Z"),
                            "exit_reason": "take_profit",
                            "quantity": "3.77400000",
                            "entry_price": "2649.0000",
                            "exit_price": "2665.0000",
                            "gross_pnl": "60.38400000",
                            "net_pnl": "55.92000000",
                            "commission": "4.46400000",
                            "slippage_bps": 5,
                        }
                    ],
                },
                completed_at=ago(590),
                created_at=ago(600),
            )
        )

    print("seeded demo data for author", author_username)


if __name__ == "__main__":
    main()
