import numpy as np
import pandas as pd
import baostock as bs
import os
import sys
import matplotlib.pyplot as plt
from datetime import datetime
import importlib  # 导入 importlib 模块
from stop_profit_loss import apply_stop_strategy  # 导入自定义的止盈止损模块

'''
# 综合指数，例如：sh.000001 上证指数，sz.399106 深证综指 等；
# 规模指数，例如：sh.000016 上证50，sh.000300 沪深300，sh.000905 中证500，sz.399001 深证成指等；
# 一级行业指数，例如：sh.000037 上证医药，sz.399433 国证交运 等；
# 二级行业指数，例如：sh.000952 300地产，sz.399951 300银行 等；
# 策略指数，例如：sh.000050 50等权，sh.000982 500等权 等；
# 成长指数，例如：sz.399376 小盘成长 等；
# 价值指数，例如：sh.000029 180价值 等；
# 主题指数，例如：sh.000015 红利指数，sh.000063 上证周期 等；
'''

# 设置 Matplotlib 支持中文显示
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']  # 使用黑体字体，Windows 系统适用
# 使用黑体字体，Windows 系统适用'SimHei'
# 如果是 macOS 系统，可以尝试 'Hiragino Sans GB'
# 如果是 Linux 系统，可以尝试 'WenQuanYi Zen Hei'
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 设置 Pandas 显示选项
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.set_option('display.float_format', lambda x: '%.4f' % x)

# 获取数据路径
def get_data_paths():
    current_file = __file__
    current_path = os.path.abspath(os.path.join(current_file, os.pardir))
    input_data_path = os.path.abspath(os.path.join(current_path, 'input'))
    output_data_path = os.path.abspath(os.path.join(current_path, 'output'))
    backtest_files_path = os.path.abspath(os.path.join(output_data_path, 'backtest_files'))
    backtest_images_path = os.path.abspath(os.path.join(output_data_path, 'backtest_images'))

    return input_data_path, output_data_path, backtest_files_path, backtest_images_path

# 获取基准指数数据
def get_benchmark_data(benchmark_code, start_date, end_date):
    # 处理日期
    date_obj = pd.to_datetime(start_date)  # 将字符串转换为日期对象
    prev_month = date_obj - pd.DateOffset(months=1)  # 计算上一个月的日期
    startdate = prev_month.strftime("%Y-%m-%d")  # 转换为字符串格式
    today = datetime.today()
    enddate = today.strftime("%Y-%m-%d")
    bs.login()  # 登录系统
    # 获取K线数据
    rs = bs.query_history_k_data_plus(benchmark_code,
                                      'date,open,high,low,close',
                                      start_date=startdate, end_date=enddate,
                                      frequency="d")
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    bs.logout()  # 登出系统
    df = pd.DataFrame(data_list, columns=rs.fields)
    df = df.fillna(0)  # 填充缺失值
    df['date'] = pd.to_datetime(df['date'])  # 转换日期列类型
    if end_date == '':
        end_date = df['date'].max().strftime("%Y-%m-%d")
    df = df[(df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))]  # 筛选日期范围
    df = df.reset_index(drop=True)  # 重置索引
    # 将以下包含数值的'close', 'open', 'high','low','volume'列转换为float型
    df['close'] = df['close'].astype(float)
    df['open'] = df['open'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)

    return df

# 获取股票数据
def prepare_data(stock, start_date, end_date):
    # if stock[0] == '0':
    #     stock_name = 'sz.' + stock
    # elif stock[0] == '6':
    #     stock_name = 'sh.' + stock
    # elif stock[0] == '3':
    #     stock_name = 'sz.' + stock
    # date_obj = pd.to_datetime(start_date)
    # prev_month = date_obj - pd.DateOffset(months=1)
    # startdate = prev_month.strftime("%Y-%m-%d")
    # today = datetime.today()
    # enddate = today.strftime("%Y-%m-%d")
    # bs.login()
    # rs = bs.query_history_k_data_plus(stock_name,
    #                                   'date,open,high,low,close,volume,turn,amount',
    #                                   start_date=startdate, end_date=enddate,
    #                                   frequency="d",
    #                                   adjustflag="2")
    # data_list = []
    # while (rs.error_code == '0') & rs.next():
    #     data_list.append(rs.get_row_data())
    # bs.logout()
    # df = pd.DataFrame(data_list, columns=rs.fields)
    # 获取K线数据文件地址和名称
    current_file = __file__
    current_path = os.path.abspath(os.path.join(current_file, os.pardir))
    stock_data_path = os.path.abspath(os.path.join(current_path, 'stock_data'))
    df = pd.read_csv(os.path.join(stock_data_path, f'{stock}.csv')).dropna().reset_index(drop=True)
    df = df.fillna(0)
    df['date'] = pd.to_datetime(df['date'])
    first_date = df['date'].min()
    if end_date == '':
        end_date = df['date'].max().strftime("%Y-%m-%d")
    last_date = df['date'].max()
    if pd.to_datetime(start_date) < first_date:
        raise ValueError(f"回测开始日期 {start_date} 小于数据起始日期 {first_date}")
    if end_date != '':
        end_date = pd.to_datetime(end_date)
        if end_date > last_date:
            raise ValueError(f"回测结束日期 {end_date} 超过数据截止日期 {last_date}")
    df = df[['date', 'close', 'open', 'high', 'low', 'volume', 'turn', 'amount']]
    df['volume'] = df['volume'].replace('', 0).astype(float)  # 将空字符串替换为0
    df['volume'] = df['volume'].fillna(0)  # 填充缺失值
    df['turn'] = df['turn'].replace('', 0).astype(float)  # 将空字符串替换为0
    df['turn'] = df['turn'].fillna(0)  # 填充缺失值
    df['amount'] = df['amount'].replace('', 0).astype(float)  # 将空字符串替换为0
    df['amount'] = df['amount'].fillna(0)  # 填充缺失值
    df = df[(df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))]
    df = df.reset_index(drop=True)  # 重置索引
    # 将以下包含数值的'close', 'open', 'high','low','volume'列转换为float型
    df['close'] = df['close'].astype(float)
    df['open'] = df['open'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)
    df['volume'] = df['volume'].astype(float)
    df['turn'] = df['turn'].astype(float)
    df['amount'] = df['amount'].astype(float)
    daily_returns = df['close'].pct_change()  # 计算日收益率
    cumulative_returns = (1 + daily_returns).cumprod()  # 计算累计收益率
    cumulative_returns[0] = 1  # 第一行设置为1
    df['cumulative_returns'] = cumulative_returns  # 添加新列
    df['pctChg'] = df['close'].pct_change()  # 计算日收益率
    df['stock_code'] = stock  # 添加股票代码列

    return df.dropna(), end_date

# 涨停跌停限制处理
def limit_up_down(data):
    stock_code = data['stock_code'].iloc[0]
    if stock_code.startswith('688'):  # 科创板
        up_limit, down_limit = 1.20, 0.80  # ±20%
    elif stock_code.startswith(('430', '830', '870', '880')):  # 北交所
        up_limit, down_limit = 1.30, 0.70  # ±30%
    else:
        up_limit, down_limit = 1.10, 0.90  # A股，±10%
    cond_cannot_buy = data['open'] > data['close'].shift(1) * up_limit
    # pos为1表示持有股票，0表示空仓。
    data.loc[cond_cannot_buy & (data['pos'] == 1), 'pos'] = None
    cond_cannot_sell = data['open'] < data['close'].shift(1) * down_limit
    data.loc[cond_cannot_sell & (data['pos'] == 0), 'pos'] = None
    data['pos'] = data['pos'].ffill()  #使用前一个有效仓位填充缺失值（None）

    return data

# 计算单支股票实际资金曲线并添加交易记录跟踪
def calculate_single_stock_equity_curve(data, initial_money, slippage, c_rate, t_rate, position_pct):
    data = data.reset_index(drop=True)  # 重置索引
    trade_records = []  # 记录交易明细
    open_buys = []      # 跟踪未平仓买入订单

    trade_type_map = {
        -1: '止损卖出',
        -2: '止盈卖出',
        -3: '策略卖出'
    }

    # 初始化资金曲线列
    columns_to_add = ['hold_num', 'stock_value', 'actual_pos', 'cash', 'equity', '手续费', '印花税']
    for col in columns_to_add:
        data[col] = 0
    data[columns_to_add] = data[columns_to_add].astype(float)
    data.iloc[0, data.columns.get_loc('cash')] = initial_money
    data.iloc[0, data.columns.get_loc('equity')] = initial_money

    for i in range(1, data.shape[0]):
        # 处理停牌日
        if data.at[i, 'open'] == 0 or data.at[i, 'volume'] == 0:
            # 保持仓位不变
            data.at[i, 'hold_num'] = data.at[i-1, 'hold_num']
            data.at[i, 'cash'] = data.at[i-1, 'cash']
            data.at[i, 'stock_value'] = data.at[i, 'hold_num'] * data.at[i, 'close']
            data.at[i, 'equity'] = data.at[i, 'cash'] + data.at[i, 'stock_value']
            continue

        # 处理交易逻辑
        prev_hold = data.at[i-1, 'hold_num']
        pos_change = data.at[i, 'pos'] != data.at[i-1, 'pos']

        if pos_change:
            theory_num = data.at[i-1, 'equity'] * data.at[i, 'pos'] * position_pct / data.at[i, 'open']
            theory_num = int(theory_num // 100 * 100)

            if theory_num >= prev_hold:
                # 买入操作
                buy_num = theory_num - prev_hold
                buy_price = data.at[i, 'open'] * (1 + slippage)
                buy_cost = buy_num * buy_price
                commission = max(round(buy_cost * c_rate, 2), 5)
                total_buy_cost = buy_cost + commission

                # 记录买入订单
                open_buys.append({
                    '数量': buy_num,
                    '价格': buy_price,
                    '手续费': commission,
                    '总成本': total_buy_cost,
                    '日期': data.at[i, 'date']
                })

                # 记录交易记录
                trade_records.append({
                    '交易类型': '买入',
                    '日期': data.at[i, 'date'],
                    '价格': buy_price,
                    '数量': buy_num,
                    '手续费': commission,
                    '印花税': 0.0,
                    '总成本': total_buy_cost,
                    '总收入': 0.0,
                    '盈亏金额': 0.0,
                    '持股天数': 0,
                    '收益率': 0.0
                })

                # 更新仓位和资金
                data.at[i, 'hold_num'] = prev_hold + buy_num
                data.at[i, 'cash'] = data.at[i-1, 'cash'] - total_buy_cost
            else:
                # 卖出操作
                sell_num = prev_hold - theory_num
                sell_price = data.at[i, 'open'] * (1 - slippage)
                sell_revenue = sell_num * sell_price
                commission = max(round(sell_revenue * c_rate, 2), 5)
                tax = round(sell_revenue * t_rate, 2)
                total_sell_revenue = sell_revenue - commission - tax

                current_stop_signal = data.at[i, 'stop_signal']  # 获取当前的止损信号

                # 匹配买入订单计算盈亏
                remaining_sell = sell_num
                while remaining_sell > 0 and open_buys:
                    buy_order = open_buys[0]
                    if buy_order['数量'] <= remaining_sell:
                        batch_sell = buy_order['数量']
                        remaining_sell -= batch_sell
                        profit = (sell_price - buy_order['价格']) * batch_sell - buy_order['手续费'] - commission - tax
                        days_held = (data.at[i, 'date'] - buy_order['日期']).days
                        return_rate = profit / buy_order['总成本'] if buy_order['总成本'] != 0 else 0.0

                        # 记录卖出交易
                        trade_records.append({
                            '交易类型': trade_type_map.get(current_stop_signal, '卖出'),
                            '日期': data.at[i, 'date'],
                            '价格': sell_price,
                            '数量': batch_sell,
                            '手续费': commission,
                            '印花税': tax,
                            '总成本': buy_order['总成本'],
                            '总收入': total_sell_revenue,
                            '盈亏金额': profit,
                            '持股天数': days_held,
                            '收益率': return_rate
                        })
                        open_buys.pop(0)
                    else:
                        batch_sell = remaining_sell
                        remaining_sell = 0
                        batch_cost = buy_order['总成本'] * (batch_sell / buy_order['数量'])
                        profit = (sell_price - buy_order['价格']) * batch_sell - (buy_order['手续费'] * (batch_sell / buy_order['数量'])) - commission - tax
                        days_held = (data.at[i, 'date'] - buy_order['日期']).days
                        return_rate = profit / batch_cost if batch_cost != 0 else 0.0

                        # 更新买入订单
                        buy_order['数量'] -= batch_sell
                        buy_order['总成本'] -= batch_cost
                        buy_order['价格'] = buy_order['总成本'] / buy_order['数量'] if buy_order['数量'] > 0 else 0.0

                        # 记录卖出交易
                        trade_records.append({
                            '交易类型': trade_type_map.get(current_stop_signal, '卖出'),
                            '日期': data.at[i, 'date'],
                            '价格': sell_price,
                            '数量': batch_sell,
                            '手续费': commission,
                            '印花税': tax,
                            '总成本': batch_cost,
                            '总收入': total_sell_revenue,
                            '盈亏金额': profit,
                            '持股天数': days_held,
                            '收益率': return_rate
                        })

                        # 更新买入订单
                        buy_order['数量'] -= batch_sell
                        buy_order['总成本'] -= batch_cost
                        buy_order['价格'] = buy_order['总成本'] / buy_order['数量'] if buy_order['数量'] > 0 else 0.0

                # 更新仓位和资金
                data.at[i, 'hold_num'] = prev_hold - sell_num
                data.at[i, 'cash'] = data.at[i-1, 'cash'] + total_sell_revenue
        else:
            # 保持仓位不变
            data.at[i, 'hold_num'] = prev_hold
            data.at[i, 'cash'] = data.at[i-1, 'cash']

        # 更新市值和总资产
        data.at[i, 'stock_value'] = data.at[i, 'hold_num'] * data.at[i, 'close']
        data.at[i, 'equity'] = data.at[i, 'cash'] + data.at[i, 'stock_value']

    # 未平仓处理
    if open_buys:
        final_date = data['date'].iloc[-1]
        final_close = data['close'].iloc[-1]
        for buy_order in open_buys:
            days_held = (final_date - buy_order['日期']).days
            current_value = buy_order['数量'] * final_close
            profit = current_value - buy_order['总成本']
            return_rate = profit / buy_order['总成本'] if buy_order['总成本'] != 0 else 0.0
            trade_records.append({
                '交易类型': '虚拟卖出',
                '日期': final_date,
                '价格': final_close,
                '数量': buy_order['数量'],
                '手续费': 0.0,
                '印花税': 0.0,
                '总成本': buy_order['总成本'],
                '总收入': current_value,
                '盈亏金额': profit,
                '持股天数': days_held,
                '收益率': return_rate
            })

    # 计算资金曲线指标
    data['equity_returns'] = data['equity'].pct_change()
    data['equity_cumulative_returns'] = (1 + data['equity_returns']).cumprod()
    data.iloc[0, data.columns.get_loc('equity_cumulative_returns')] = 1

    return data, trade_records

# 计算账户整体资金曲线
def calculate_account_equity_curve(stocks_data):
    dates = sorted(set(stocks_data[0]['date']))  # 获取所有日期
    dates = pd.to_datetime(dates)  # 将日期转换为 Pandas 日期格式
    # 初始化账户数据 DataFrame，包含现金、股票市值、手续费、印花税、总资产、总资产收益率、总资产累积收益率等字段。
    account_data = pd.DataFrame({
        'date': dates,
        'cash': [0.0] * len(dates),
        'stock_value': [0.0] * len(dates),
        '手续费': [0.0] * len(dates),
        '印花税': [0.0] * len(dates),
        'equity': [0.0] * len(dates),
        'equity_returns': [0.0] * len(dates),
        'equity_cumulative_returns': [1.0] * len(dates)
    })
    # 遍历每个交易日
    for i, date in enumerate(dates):
        # 计算当日总现金、总股票市值、总手续费、总印花税、总资产等指标。
        total_cash = 0
        total_market_value = 0
        total_commission = 0
        total_tax = 0
        for stock_data in stocks_data:
            stock_row = stock_data[stock_data['date'] == date]
            if not stock_row.empty:
                total_cash += stock_row['cash'].values[0]
                total_market_value += stock_row['stock_value'].values[0]
                total_commission += stock_row['手续费'].values[0]
                total_tax += stock_row['印花税'].values[0]
        account_data.loc[i, 'cash'] = total_cash
        account_data.loc[i, 'stock_value'] = total_market_value
        account_data.loc[i, '手续费'] = total_commission
        account_data.loc[i, '印花税'] = total_tax
        account_data.loc[i, 'equity'] = total_cash + total_market_value
        # 计算每日收益率和累积收益率
        if i > 0:
            prev_total_asset = account_data.loc[i - 1, 'equity']  # 前一日总资产
            if prev_total_asset == 0:  # 避免除以零错误
                account_data.loc[i, 'equity_returns'] = 0.0
            else:
                account_data.loc[i, 'equity_returns'] = (account_data.loc[
                                                             i, 'equity'] - prev_total_asset) / prev_total_asset

    # 总资产累积收益率计算
    account_data['equity_cumulative_returns'] = (1 + account_data['equity_returns']).cumprod()
    account_data.loc[0, 'equity_cumulative_returns'] = 1  # 确保首日为1

    return account_data

# 计算各指标
def calculate_metrics(account_data, risk_free_rate, initial_money):
    # 总资产回测收益率
    final_equity = account_data['equity'].iloc[-1]
    total_return = (final_equity - initial_money) / initial_money
    # 年化收益率
    final_cumulative_return = account_data['equity_cumulative_returns'].iloc[-1]
    n = len(account_data)
    annualized_return = (final_cumulative_return) ** (252 / n) - 1
    # 夏普比率
    daily_returns = account_data['equity_returns'].dropna()
    avg_daily_return = daily_returns.mean()
    std_daily_return = daily_returns.std()
    if std_daily_return == 0:
        sharpe_ratio = np.nan
    else:
        sharpe_ratio = (avg_daily_return - risk_free_rate / 252) / std_daily_return * np.sqrt(252)
    # 最大回撤
    cumulative_returns = account_data['equity_cumulative_returns']
    running_max = np.maximum.accumulate(cumulative_returns)
    drawdown = (cumulative_returns - running_max) / running_max
    max_drawdown = drawdown.min()
    # 胜率：正收益天数除以总交易天数
    winning_days = (daily_returns > 0).sum()
    total_days = len(daily_returns)
    winning_rate = winning_days / total_days
    # 计算 Sortino 比率：下行波动率
    daily_returns = account_data['equity_returns'].dropna()
    mar = risk_free_rate / 252  # 日无风险利率作为 MAR
    downside_returns = daily_returns[daily_returns < mar]
    if len(downside_returns) == 0:
        sortino_ratio = np.nan
    else:
        downside_std = np.std(downside_returns)
        if downside_std == 0:
            sortino_ratio = np.nan
        else:
            avg_daily_return = daily_returns.mean()
            sortino_ratio = (avg_daily_return - mar) / downside_std * np.sqrt(252)
    metrics = {
        '总资产回测收益率': total_return,
        '年化收益率': annualized_return,
        '夏普比率': sharpe_ratio,
        '最大回撤': max_drawdown,
        '胜率': winning_rate,
        'Sortino比率': sortino_ratio,
    }

    return metrics

# 绘制对比曲线
def plot_cumulative_returns(stock, start_date, end_date, account_data, benchmark_data, metrics, module_name):
    fig, ax = plt.subplots(figsize=(18, 6))
    # 添加数据偏移，使累积收益率从0开始显示
    strategy_plot = account_data['equity_cumulative_returns'] - 1
    benchmark_plot = benchmark_data['benchmark_cumulative_returns'] - 1
    ax.plot(strategy_plot, label='策略收益', color='blue')
    ax.plot(benchmark_plot, label='基准收益', color='red')
    plt.title(f'{stock}_{start_date}-{end_date}_{module_name}_策略收益 vs 基准收益')
    plt.xlabel('天数')
    plt.ylabel('累积收益率')
    plt.grid(axis='y', linestyle='--')
    plt.legend()

    # 标注最大回撤区间
    cumulative_returns = account_data['equity_cumulative_returns']
    running_max = np.maximum.accumulate(cumulative_returns)
    drawdown = (cumulative_returns - running_max) / running_max
    max_drawdown = drawdown.min()
    max_drawdown_index = drawdown.idxmin()
    # 检查 running_max[:max_drawdown_index] 是否为空
    if len(running_max[:max_drawdown_index]) == 0:
        prev_max_index = max_drawdown_index
    else:
        prev_max_index = running_max[:max_drawdown_index].idxmax()
    next_max_index = (running_max[max_drawdown_index:] == running_max[max_drawdown_index]).idxmax()
    plt.axvspan(prev_max_index, next_max_index, color='lightblue', alpha=0.3)
    # 格式化指标信息
    # 要删除的列名列表
    keys_to_drop = ['指标名称', '股票代码', '开始日期', '结束日期']
    for key in keys_to_drop:
        if key in metrics:
            del metrics[key]
    metrics_text = ' | '.join(
        [f'{key}: {value}' if isinstance(value, (int, float)) else f'{key}: {value}' for key, value in
         metrics.items()])
    plt.figtext(0.5, 0.02, metrics_text, ha='center', va='bottom', fontsize=10)

    return fig

# 主函数
def main(stock_pool, start_date, end_date, benchmark_code, stop_params):
    # 1.回测参数设定
    initial_money = 10000  # 每支股票初始资金
    n = len(stock_pool)
    # 滑点、佣金、印花税设定（可根据实际情况调整）
    total_initial_money = initial_money * n  # 总初始资金
    slippage = 0.003  # 滑点
    c_rate = 5.0 / 10000  # 佣金比例
    t_rate = 1.0 / 1000  # 印花税比例
    position_pct = 0.95  # 仓位比例
    risk_free_rate = 0.027  # 无风险利率
    # 初始化最佳总收益率
    best_total_return = float('-inf')
    # 获取当前时间
    current_time = datetime.now().strftime("%Y%m%d-%H")
    # 2.获取数据路径
    # 调用 get_data_paths 函数，获取输入数据、输出数据、预测数据、模型保存和绘图保存的路径
    input_data_path, output_data_path, backtest_files_path, backtest_images_path = get_data_paths()
    # 3.获取基准数据并计算基准收益率
    benchmark_df = get_benchmark_data(benchmark_code, start_date, end_date)  # 调用 get_benchmark_data 函数获取基准数据
    benchmark_df['date'] = pd.to_datetime(benchmark_df['date'])  # 转换日期列类型
    benchmark_df = benchmark_df.sort_values('date')  # 按日期排序
    benchmark_df['benchmark_returns'] = benchmark_df['close'].pct_change()  # 计算日收益率
    benchmark_df['benchmark_cumulative_returns'] = (1 + benchmark_df['benchmark_returns']).cumprod()  # 计算累计收益率
    benchmark_df.loc[benchmark_df.index[0], 'benchmark_cumulative_returns'] = 1  # 第一行设置为1,使用loc避免链式赋值警告
    print('完成基准收益的回测。')

    # 动态导入 GF_buy_sell_signal 模块
    module = importlib.import_module('GF_buy_sell_signal')
    # 获取所有指标函数名
    indicator_functions = [name.replace('_signal', '') for name in dir(module) if name.endswith('_signal')]

    all_metrics_df = pd.DataFrame()  # 初始化一个空的 DataFrame
    best_total_return = -np.inf
    best_module_name = None
    best_merged_data = None
    best_trades_df = None
    best_fig = None

    for module_name in indicator_functions:
        print(f"开始回测指标: {module_name}")
        # 4.计算所有股票的回测数据
        stocks_data = []
        all_trades = []  # 汇总所有股票交易记录
        for stock in stock_pool:
            # 4.1 数据准备
            data, enddate = prepare_data(stock, start_date, end_date)
            if end_date == '':
                end_date = enddate.strftime('%Y-%m-%d')
            # 4.2 导入策略
            technical_indicator = getattr(module, module_name + '_signal')
            data = technical_indicator(data)
            data.loc[data[module_name + '_signal'] == 0, module_name + '_signal'] = np.nan  # 将卖出信号的0设为NaN
            data['pos'] = data[module_name + '_signal'].shift()  # 前一天的信号:1为买入，-1为卖出，NaN为不操作，将上一行的signal值赋给下一行的pos值
            data.loc[data['pos'] == -1, 'pos'] = 0  # 将卖出信号的pos值由-1设为0
            data['pos'] = data['pos'].ffill()  # 用前一个有效信号填充缺失值（NaN）
            data['pos'] = data['pos'].fillna(0)  # 用0填充缺失值（NaN）
            data[module_name + '_signal'] = data[module_name + '_signal'].fillna(0)  # 信号列的缺失值设为0,表示不操作
            # === 止盈止损处理 ===
            data = apply_stop_strategy(data, module_name, **stop_params)
            # 轮询数据，根据条件修改pos值
            for i in range(1, len(data)):
                if data.iloc[i][module_name + '_signal'] == -1 and data.iloc[i][
                    'stop_signal'] == -3:
                    data.at[data.index[i], 'pos'] = 1
            data['pos'] = data['pos'].ffill().fillna(0)  # 最终信号处理
            data['pos'] = data['pos'].fillna(0)  # 为防止出现NaN,用0来填充缺失值
            # 4.3 考虑涨停跌停限制
            data = limit_up_down(data)
            # 4.4 计算单支股票实际资金曲线
            data, trade_records = calculate_single_stock_equity_curve(data, initial_money, slippage, c_rate, t_rate, position_pct)
            stocks_data.append(data)
            # 4.5 处理交易记录
            if trade_records:
                trade_df = pd.DataFrame(trade_records)
                trade_df['股票代码'] = stock
                all_trades.append(trade_df)
            print(
                f"[{datetime.now()}] 股票{stock} 策略买入{data['buy_price'].count()}次，策略卖出{data[data['stop_signal'] == -3].shape[0]}次，止盈触发卖出{data[data['stop_signal'] == -2].shape[0]}次，止损触发卖出{data[data['stop_signal'] == -1].shape[0]}次。")
            print(f'完成{stock}的回测。')

        # 5.保存交易记录到 CSV
        if all_trades:
            trades_df = pd.concat(all_trades, ignore_index=True)
            # 插入累计盈亏列
            trades_df.insert(trades_df.columns.get_loc('盈亏金额') + 1, '累计盈亏', 0)
            # 按股票代码分组计算累计盈亏
            trades_df['累计盈亏'] = trades_df.groupby('股票代码')['盈亏金额'].cumsum().round(2)
            # 按照要求重新排列列顺序
            new_column_order = ['股票代码', '日期', '交易类型', '价格', '数量', '持股天数', '手续费', '印花税',
                                '总成本',
                                '总收入', '收益率', '盈亏金额', '累计盈亏']
            trades_df = trades_df[new_column_order]
            # 对除数量、手续费、印花税、持股天数外的数值列保留两位小数
            columns_to_round = [col for col in trades_df.columns if
                                col not in ['股票代码', '日期', '交易类型', '数量', '手续费', '印花税', '持股天数']]
            trades_df[columns_to_round] = trades_df[columns_to_round].round(2)
        else:
            trades_df = None

        # 6.计算账户资金曲线
        account_data = calculate_account_equity_curve(stocks_data)
        # 7.合并基准数据和账户数据
        merged_data = pd.merge_asof(
            account_data.sort_values('date'),
            benchmark_df[['date', 'benchmark_cumulative_returns']].sort_values('date'),
            on='date',
            direction='nearest'
        )
        merged_data['benchmark_cumulative_returns'] = merged_data['benchmark_cumulative_returns'].ffill()  # 用前一个有效累计收益填充缺失值（NaN）
        # 8.计算指标
        metrics = calculate_metrics(merged_data, risk_free_rate, total_initial_money)
        # 计算基准总收益率
        benchmark_total_return = np.nan
        if not merged_data.empty and 'benchmark_cumulative_returns' in merged_data.columns:
            benchmark_total_return = merged_data['benchmark_cumulative_returns'].iloc[-1] - 1
        metrics['基准收益率'] = benchmark_total_return  # 添加到指标字典
        if all_trades:  # 检查是否存在交易记录
            metrics['止损次数'] = round(trades_df[trades_df['交易类型'] == '止损卖出'].shape[0], 0)
            metrics['止盈次数'] = round(trades_df[trades_df['交易类型'] == '止盈卖出'].shape[0], 0)
        else:
            metrics['止损次数'] = 0
            metrics['止盈次数'] = 0

        metrics['指标名称'] = module_name
        metrics['股票代码'] = stock_pool
        metrics['开始日期'] = start_date
        metrics['结束日期'] = end_date

        keys_to_round = [
            '总资产回测收益率', '基准收益率', '年化收益率',
            '夏普比率', '最大回撤', '胜率', 'Sortino比率'
        ]
        # 遍历指定的键，对其对应的值进行四舍五入
        for key in keys_to_round:
            if key in metrics:
                metrics[key] = round(metrics[key], 3)

        # 将 metrics 字典转换为 DataFrame
        metrics_df = pd.DataFrame([metrics])
        # 与之前的 DataFrame 进行上下合并
        all_metrics_df = pd.concat([all_metrics_df, metrics_df], ignore_index=True)

        # 记录总资产回测收益率最高对应的指标信息
        if metrics['总资产回测收益率'] > best_total_return:
            best_total_return = metrics['总资产回测收益率']
            best_module_name = module_name
            best_merged_data = merged_data
            best_trades_df = trades_df
            best_fig = plot_cumulative_returns(stock_pool, start_date, end_date, merged_data, benchmark_df, metrics, module_name)

    # 保存所有指标的评估数据表
    all_metrics_df = all_metrics_df[['指标名称', '股票代码', '开始日期', '结束日期', '总资产回测收益率', '基准收益率', '年化收益率', '夏普比率', '最大回撤', '胜率', 'Sortino比率']]
    all_metrics_df = all_metrics_df.sort_values(by='总资产回测收益率', ascending=False)
    columns_to_round = ['总资产回测收益率', '基准收益率', '年化收益率', '夏普比率', '最大回撤', '胜率', 'Sortino比率']
    # 对指定列进行四舍五入保留三位小数
    all_metrics_df[columns_to_round] = all_metrics_df[columns_to_round].round(3)
    all_metrics_df['股票代码'] = '|'.join(stock_pool)
    all_metrics_df.to_csv(os.path.join(backtest_files_path, f'all_indicators_{stock_pool}_{current_time}_equity_cumulative_returns_backtest.csv'), index=False)

    # 保存总资产回测收益率最高的指标的相关数据
    if best_module_name:
        # 保存账户数据（包含基准收益率）
        columns_to_round = ['cash', 'stock_value', 'equity', 'equity_returns', 'equity_cumulative_returns',
                            'benchmark_cumulative_returns']
        best_merged_data[columns_to_round] = best_merged_data[columns_to_round].round(3)
        best_merged_data.to_csv(
            os.path.join(backtest_files_path, f'{best_module_name}_trategy_{stock_pool}_{current_time}_account_equity_curve.csv'),
            index=False)
        stage_end_date = best_merged_data.tail(1)['date'].values[-1]
        best_stage_return = round(best_merged_data.tail(1)['equity_cumulative_returns'].values[-1] - 1, 3)
        benchmark_return = round(best_merged_data.tail(1)['benchmark_cumulative_returns'].values[-1] - 1, 3)

        # 保存交易记录
        if best_trades_df is not None:
            best_trades_df.to_csv(
                os.path.join(backtest_files_path, f'{best_module_name}_{stock_pool}_trade_record_{current_time}_backtest.csv'),
                index=False)

        # 保存可视化图表
        if best_fig is not None:
            best_fig.savefig(os.path.join(backtest_images_path, f'{best_module_name}_trategy_{stock_pool}_{current_time}_backtest_image.png'))
            plt.close(best_fig)

    return stage_end_date, best_stage_return, best_module_name, benchmark_return

if __name__ == "__main__":
    stock_pool = ['300189']
    start_date = '2024-01-01'
    end_date = ''
    stock = stock_pool[0]
    if len(stock_pool) > 1:
        benchmark_code = 'sh.000300'  # 基准指数
    elif len(stock_pool) == 1:
        if stock[0] == '0':
            benchmark_code = 'sz.' + stock
        elif stock[0] == '6':
            benchmark_code = 'sh.' + stock
        elif stock[0] == '3':
            benchmark_code = 'sz.' + stock
    # 止盈止损参数设置
    stop_params = {
        'stop_loss_pct': 0.03,  # 5%止损
        'stop_profit_pct': 0.5,  # 15%触发止盈
        'drawdown_pct': 0.05  # 5%回落止盈
    }
    main(stock_pool, start_date, end_date, benchmark_code, stop_params)