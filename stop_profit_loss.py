import pandas as pd
import numpy as np


def apply_stop_strategy(data,module_name, **stop_params):
    """
    参数化止盈止损策略
    :param data: 包含 pos 信号的DataFrame
    :param stop_params: 字典参数，必须包含：
        stop_loss_pct - 止损比例（0.03 表示3%）
        stop_profit_pct - 止盈触发比例（0.15 表示15%）
        drawdown_pct - 回落止盈比例（0.03 表示3%）
    """
    # 参数校验
    required_params = ['stop_loss_pct', 'stop_profit_pct', 'drawdown_pct']
    for p in required_params:
        if p not in stop_params:
            raise ValueError(f"Missing required parameter: {p}")
    df = data.copy()

    # 初始化信号列
    df['stop_signal'] = 0  # -1:止损, -2:止盈
    df['buy_price'] = np.nan
    df['highest_price'] = np.nan
    df['position_status'] = 0  # 新增：持仓状态（1=持仓，0=空仓）

    # 参数解包
    stop_loss = 1 - stop_params['stop_loss_pct']
    stop_profit = 1 + stop_params['stop_profit_pct']
    drawdown = 1 - stop_params['drawdown_pct']

    # 状态跟踪变量
    in_position = False
    current_buy_price = np.nan
    current_max_price = np.nan
    stop_triggered = False

    # 获取列的位置（在循环外预先计算）
    buy_price_col = df.columns.get_loc('buy_price')
    highest_price_col = df.columns.get_loc('highest_price')
    position_status_col = df.columns.get_loc('position_status')
    stop_signal_col = df.columns.get_loc('stop_signal')
    pos_col = df.columns.get_loc('pos')
    signal_col = df.columns.get_loc(module_name + '_signal')

    for i in range(len(df)):
        # 跳过停牌日（保留持仓状态）
        if df.iloc[i]['volume'] == 0:
            if in_position:
                df.iloc[i, buy_price_col] = current_buy_price
                df.iloc[i, highest_price_col] = current_max_price
                df.iloc[i, position_status_col] = 1
            continue

        if not in_position:
            # 检测买入信号
            if df.iloc[i, signal_col] == 1:
                current_buy_price = df.iloc[i]['open']
                current_max_price = current_buy_price
                in_position = True
                stop_triggered = False
                df.iloc[i, buy_price_col] = current_buy_price
                df.iloc[i, highest_price_col] = current_max_price
                df.iloc[i, position_status_col] = 1
        else:
            # 更新最高价
            current_max_price = max(current_max_price, df.iloc[i]['high'])
            df.iloc[i, highest_price_col] = current_max_price
            df.iloc[i, position_status_col] = 1

            # 计算触发条件
            open_price = df.iloc[i]['open']  # 强制定义，确保在持仓状态下始终存在

            # 止损检查
            if open_price < current_buy_price * stop_loss:
                df.iloc[i, stop_signal_col] = -1
                in_position = False
                stop_triggered = True
                df.iloc[i, position_status_col] = 0
                df.iloc[i, pos_col] = 0
                current_buy_price = np.nan
                current_max_price = np.nan
                continue

            # 止盈检查
            if current_max_price >= current_buy_price * stop_profit:
                if open_price < current_max_price * drawdown:
                    df.iloc[i, stop_signal_col] = -2
                    in_position = False
                    stop_triggered = True
                    df.iloc[i, position_status_col] = 0
                    df.iloc[i, pos_col] = 0
                    current_buy_price = np.nan
                    current_max_price = np.nan
                    continue

            # 处理原始卖出信号
            if df.iloc[i, signal_col] == -1:
                df.iloc[i, stop_signal_col] = -3
                in_position = False
                stop_triggered = True
                df.iloc[i, position_status_col] = 0
                df.iloc[i, pos_col] = 0
                current_buy_price = np.nan
                current_max_price = np.nan

        # 根据 stop_triggered 状态更新 pos
        if stop_triggered:
            df.iloc[i, pos_col] = 0
            if df.iloc[i, signal_col] == 1:
                stop_triggered = False

    return df