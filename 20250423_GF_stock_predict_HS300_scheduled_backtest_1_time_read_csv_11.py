import os
import re
import time
import schedule
import ast
import sys
import pandas as pd
from volcenginesdkarkruntime import Ark
import GF_factors_count
import query_profit
from datetime import datetime
from wxpusher import WxPusher
import GF_factors_backtest_read_csv
import baostock as bs

# ====================== 全局配置 ======================
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', None)

current_file = __file__
current_path = os.path.abspath(os.path.join(current_file, os.pardir))
economic_indicators_data_path = os.path.abspath(os.path.join(current_path, 'economic_data'))
stock_data_path = os.path.abspath(os.path.join(current_path, 'stock_data'))

# 沪深300指数股代码列表
stock_code_list = ['601788', '600050', '601021', '603019', '601166', '600460', '601939', '600031', '600010', '600938', '688169', '002920', '600150', '600115', '002180', '002241', '000708', '601669', '603806', '601728', '600011', '600803', '600026', '601919', '600030', '000568', '300394', '600600', '601006', '601607', '300782', '002422', '600660', '601009', '600025', '603799', '600183', '601117', '601838', '000063', '002027', '601236', '002938', '603296', '601658', '601136', '603659', '688126', '000596', '601169', '600009', '601668', '300760', '000338', '600018', '300014', '000768', '600519', '600219', '000630', '601186', '600989', '601989', '600941', '600489', '601238', '000776', '600584', '600900', '000858', '600918', '300896', '600048', '600085', '601878', '002459', '600875', '601916', '601818', '601618', '601100', '603993', '601229', '603195', '600426', '601877', '600089', '603986', '600760', '002916', '600377', '601336', '601901', '300015', '002648', '601899', '300502', '601633', '601601', '600160', '300832', '600958', '600036', '000538', '601012', '000617', '601816', '300759', '301269', '002415', '000792', '688271', '601398', '300442', '600887', '600690', '600061', '001965', '600919', '600176', '001979', '002049', '000002', '002028', '600066', '300628', '002252', '601138', '688012', '688009', '300999', '601225', '688041', '688599', '600436', '001289', '688981', '300122', '300661', '002594', '000876', '000807', '601868', '000661', '600570', '688111', '688256', '600515', '000725', '300316', '601865', '600039', '688036', '300498', '601881', '600795', '600015', '605117', '600276', '002460', '603501', '600438', '600926', '600332', '002001', '601127', '600019', '603259', '688008', '603369', '002129', '000895', '603833', '688472', '000975', '601857', '000800', '002709', '603260', '002236', '300274', '002601', '000999', '600027', '000786', '000938', '002142', '002311', '688506', '601377', '605499', '600233', '002230', '600111', '601318', '600028', '601985', '601058', '600745', '601699', '603392', '600188', '600845', '601766', '002050', '000100', '300418', '600741', '300979', '600372', '688187', '600547', '003816', '601800', '002007', '600016', '002555', '601628', '600104', '600999', '300413', '002812', '601111', '601808', '300433', '688303', '601288', '600029', '600161', '002371', '600406', '600415', '688082', '600886', '600809', '000425', '601088', '002493', '601066', '601059', '000977', '002714', '000408', '300750', '002179', '601888', '002736', '300308', '600905', '601689', '300408', '601799', '600023', '002271', '601390', '601328', '000333', '601319', '300033', '601211', '600893', '688396', '601600', '600588', '600196', '603288', '300059', '600674', '000983', '002475', '600309', '601995', '600000', '002304', '002466', '000001', '601898', '688223', '002352', '002074', '601698', '300124', '600585', '601998', '000651', '601688', '300450', '600482', '000301', '000157', '601872', '000625', '601988', '300347', '601360', '600362', '600346', '000166', '000963', '002463']
# 记录当前选取的列表索引
current_index = 0

# 循环按顺序拉取股票代码
def hs300_stock(number):
    global current_index
    selected_stocks = []
    for _ in range(number):
        selected_stocks.append(stock_code_list[current_index].strip())
        current_index = (current_index + 1) % len(stock_code_list)
    return selected_stocks


# ====================== 工具函数 ======================
def add_suffix_1(stock_name1):
    """原始后缀添加函数（完全保留）"""
    first_digit = stock_name1[0]
    if first_digit in ['0', '3']:
        return 'sz.' + stock_name1
    elif first_digit == '6':
        return 'sh.' + stock_name1
    elif first_digit == '8':
        return 'bj.' + stock_name1

# ====================== 获取股票K线数据 ======================
def get_stock_data(stock_code_list, start_date, end_date):
    # 处理日期
    date_obj = pd.to_datetime(start_date)  # 将字符串转换为日期对象
    prev_month = date_obj - pd.DateOffset(months=1)  # 计算上一个月的日期
    startdate = prev_month.strftime("%Y-%m-%d")  # 转换为字符串格式
    today = datetime.today()
    enddate = today.strftime("%Y-%m-%d")
    bs.login()  # 登录系统
    for stock_code in stock_code_list:
        # 获取K线数据
        rs = bs.query_history_k_data_plus(stock_code,
                                          'date,open,high,low,close,volume,turn,amount',
                                          start_date=startdate, end_date=enddate,
                                          frequency="d")
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        df = pd.DataFrame(data_list, columns=rs.fields)
        stock_name = stock_code.split('.')[1]
        df.to_csv(f"{stock_data_path}/{stock_name}.csv", index=False)  # 保存为CSV文件
    bs.logout()  # 登出系统

# ====================== 数据处理模块 ======================
def process_daily_data(stock_name2):
    """完整保留原始数据处理流程"""
    daily_data, stock_c_name, pd_data = query_profit.query_indicators(stock_name2)
    df_orign = daily_data.fillna(0)
    df = GF_factors_count.GF_stock(df_orign)
    df = df.dropna(axis=1, how='all')
    columns_to_concat = df_orign[['date', 'peTTM', 'pbMRQ', 'psTTM', 'pcfNcfTTM']]
    df = pd.concat([df, columns_to_concat], axis=1)
    df = df.tail(30)
    return df, stock_c_name, pd_data


def rename_and_order_columns(df):
    """完整保留列重命名和顺序调整"""
    new_columns = {
        'date': '日期',
        'open': '开盘价',
        'high': '最高价',
        'low': '最低价',
        'close': '收盘价',
        'volume': '成交量',
        'turn': '换手率',
        'amount': '成交额',
        'pctChg': '涨跌幅',
        'DPO': '区间震荡线_DPO',
        'BullPower': '多头力量',
        'BearPower': '空头力量',
        'TII': '趋势指标_TII',
        'PO': '价格振荡指标_PO',
        'MADisplaced': '位移移动平均线',
        'T3': 'T3指标',
        'POS': '价格振荡指标_POS',
        'PAC_UPPER': '价格通道_PAC上轨',
        'PAC_LOWER': '价格通道_PAC下轨',
        'ADTM': '动态买卖气指标_ADTM',
        'ZLMACD': '主力进出指标_ZLMACD',
        'TMA': '三角移动平均线',
        'TYPMA1': '典型价格移动平均线_TYPMA1',
        'TYPMA2': '典型价格移动平均线_TYPMA2',
        'KDJD_K': 'KDJD指标_K值',
        'KDJD_D': 'KDJD指标_D值',
        'VMA': '成交量加权移动平均',
        'BIAS': '乖离率',
        'WMA': '加权移动平均线',
        'DDI': '方向标准离差指数_DDI',
        'HMA': '赫尔移动平均线',
        'SROC': '平滑变动率指标_SROC',
        'EXPMA': '指数移动平均_EXPMA_12',
        'DC_UPPER': '唐奇安通道_DC上轨',
        'DC_LOWER': '唐奇安通道_DC下轨',
        'DC_MIDDLE': '唐奇安通道_DC中轨',
        'VIDYA': '可变指数动态平均线',
        'Qstick': 'Q棒指标',
        'FB_UPPER': '斐波那契通道_FB上轨',
        'FB_LOWER': '斐波那契通道_FB下轨',
        'DEMA': '双指数移动平均线',
        'APZ_UPPER': '自适应价格通道_APZ上轨',
        'APZ_LOWER': '自适应价格通道_APZ下轨',
        'ASI': '振动升降指数_ASI',
        'ASIT': '振动升降指数_ASIT',
        'ArronUp': '阿隆指标_上升线',
        'ArronDown': '阿隆指标_下降线',
        'ArronOs': '阿隆振荡指标',
        'KC_Upper': '肯特纳通道_KC上轨',
        'KC_Lower': '肯特纳通道_KC下轨',
        'MTM': '动量指标_MTM',
        'CR': '变异率_CR',
        'BOP': '均势指标_BOP',
        'HULLMA': '赫尔移动平均线_HULLMA',
        'COPP': '科林通道指标_COPP',
        'ENV_UPPER': '轨道线_ENV上轨',
        'ENV_LOWER': '轨道线_ENV下轨',
        'RSIH': '相对强弱指标_RSIH',
        'LMA': '低价移动平均线',
        'TSI': '真实强度指标_TSI',
        'BIAS36': '乖离率_36日',
        'UOS': '终极摆动指标_UOS',
        'DZRSI_Upper': '多空相对强弱指标_DZRSI上轨',
        'DZRSI_Lower': '多空相对强弱指标_DZRSI下轨',
        'DZCCI_Upper': '多空顺势指标_DZCCI上轨',
        'DZCCI_Lower': '多空顺势指标_DZCCI下轨',
        'CMF': '资金流量指标_CMF',
        'PPO': '价格振荡百分比指标_PPO',
        'PPO_SIGNAL': '价格振荡百分比指标_PPO信号线',
        'RWIH': '相对强弱指标_RWIH',
        'RWIL': '相对强弱指标_RWIL',
        'ATR': '平均真实波动范围_ATR',
        'WAD': '威廉累积离散量_WAD',
        'WADMA': '威廉累积离散量_WAD移动平均线',
        'KST': '动能指标_KST',
        'VI_plus': '正趋向指标_VI+',
        'VI_minus': '负趋向指标_VI-',
        'DMA': '动态买卖气指标_DMA',
        'MICD': '多空指标_MICD',
        'RCCD': '相对通道指标_RCCD',
        'KAMA': '考夫曼自适应移动平均线',
        'AWS': '平均摆动指标_AWS',
        'AR': '买卖意愿指标_AR',
        'BR': '买卖意愿指标_BR',
        'ADXR': '平均趋向指数_ADXR',
        'SMI': '平滑指标_SMI',
        'SMIMA': '平滑指标_SMI移动平均线',
        'SI': '摆动指标_SI',
        'ASIMA': '摆动指标_SI移动平均线',
        'DO': '动向指标_DO',
        'DBCD': '多空指标_DBCD',
        'CV': '变异系数指标_CV',
        'KDJ_K': '随机指标_KDJ_K值',
        'KDJ_D': '随机指标_KDJ_D值',
        'KDJ_J': '随机指标_KDJ_J值',
        'RMI': '相对动量指标_RMI',
        'SKDJ_K': '慢速随机指标_SKDJ_K值',
        'SKDJ_D': '慢速随机指标_SKDJ_D值',
        'CCI': '顺势指标_CCI',
        'RSI': '相对强弱指标_RSI',
        'ROC': '变动速率指标_ROC',
        'WR': '威廉指标_WR',
        'WR1': '威廉指标_WR1',
        'STC': '随机指标_STC',
        'RVI': '相对活力指数_RVI',
        'RSIS': '相对强弱指标_RSIS',
        'MAAMT': '成交额移动平均线',
        'SROCVOL': '平滑成交量变动率',
        'PVO': '成交量百分比振荡指标',
        'BIASVOL': '成交量乖离率',
        'MACDVOL': '成交量指数平滑异同移动平均线',
        'MACDVOL_SIGNAL': '成交量指数平滑异同移动平均线信号线',
        'ROCVOL': '成交量变动速率指标',
        'VWAP': '成交量加权平均价格',
        'FI': '资金流量指标_FI',
        'NVI': '负成交量指标',
        'PVT_MA1': '价量趋势指标_PVT移动平均线1',
        'PVT_MA2': '价量趋势指标_PVT移动平均线2',
        'RSIV': '成交量相对强弱指标',
        'AMV1': '平均成交量指标_AMV1',
        'AMV2': '平均成交量指标_AMV2',
        'VRAMT': '成交额变异率',
        'WVAD': '威廉变异离散量',
        'OBV': '能量潮指标_OBV',
        'PVI': '正成交量指标',
        'TMF': '真实货币流量',
        'MFI': '资金流量指标_MFI',
        'ADOSC': '累积/派发振荡指标',
        'VAO_MA1': '成交量振荡指标_VAO移动平均线1',
        'VAO_MA2': '成交量振荡指标_VAO移动平均线2',
        'VR': '成交量比率_VR',
        'KO': '价格振荡指标_KO',
        'EMV': '简易波动指标_EMV',
        'peTTM': '滚动市盈率',
        'pbMRQ': '市净率',
        'psTTM': '滚动市销率',
        'pcfNcfTTM': '滚动市现率'
    }
    df.rename(columns=new_columns, inplace=True)
    ordered_columns = [
        '日期', '开盘价', '最高价', '最低价', '收盘价', '成交量', '换手率', '成交额', '涨跌幅', '滚动市盈率', '市净率', '滚动市销率', '滚动市现率',
'区间震荡线_DPO', '多头力量', '空头力量', '趋势指标_TII', '价格振荡指标_PO', '位移移动平均线', 'T3指标', '价格振荡指标_POS', '价格通道_PAC上轨',
'价格通道_PAC下轨', '动态买卖气指标_ADTM', '主力进出指标_ZLMACD', '三角移动平均线', '典型价格移动平均线_TYPMA1', '典型价格移动平均线_TYPMA2',
'KDJD指标_K值', 'KDJD指标_D值', '成交量加权移动平均', '乖离率', '加权移动平均线', '方向标准离差指数_DDI', '赫尔移动平均线', '平滑变动率指标_SROC',
'指数移动平均_EXPMA_12', '唐奇安通道_DC上轨', '唐奇安通道_DC下轨', '唐奇安通道_DC中轨', '可变指数动态平均线', 'Q棒指标', '斐波那契通道_FB上轨',
'斐波那契通道_FB下轨', '双指数移动平均线', '自适应价格通道_APZ上轨', '自适应价格通道_APZ下轨', '振动升降指数_ASI', '振动升降指数_ASIT',
'阿隆指标_上升线', '阿隆指标_下降线', '阿隆振荡指标', '肯特纳通道_KC上轨', '肯特纳通道_KC下轨', '动量指标_MTM', '变异率_CR', '均势指标_BOP',
'赫尔移动平均线_HULLMA', '科林通道指标_COPP', '轨道线_ENV上轨', '轨道线_ENV下轨', '相对强弱指标_RSIH', '低价移动平均线', '真实强度指标_TSI',
'乖离率_36日', '终极摆动指标_UOS', '多空相对强弱指标_DZRSI上轨', '多空相对强弱指标_DZRSI下轨', '多空顺势指标_DZCCI上轨', '多空顺势指标_DZCCI下轨',
'资金流量指标_CMF', '价格振荡百分比指标_PPO', '价格振荡百分比指标_PPO信号线', '相对强弱指标_RWIH', '相对强弱指标_RWIL', '平均真实波动范围_ATR',
'威廉累积离散量_WAD', '威廉累积离散量_WAD移动平均线', '动能指标_KST', '正趋向指标_VI+', '负趋向指标_VI-', '动态买卖气指标_DMA', '多空指标_MICD',
'相对通道指标_RCCD', '考夫曼自适应移动平均线', '平均摆动指标_AWS', '买卖意愿指标_AR', '买卖意愿指标_BR', '平均趋向指数_ADXR', '平滑指标_SMI',
'平滑指标_SMI移动平均线', '摆动指标_SI', '摆动指标_SI移动平均线', '动向指标_DO', '多空指标_DBCD', '变异系数指标_CV', '随机指标_KDJ_K值',
'随机指标_KDJ_D值', '随机指标_KDJ_J值', '相对动量指标_RMI', '慢速随机指标_SKDJ_K值', '慢速随机指标_SKDJ_D值', '顺势指标_CCI', '相对强弱指标_RSI',
'变动速率指标_ROC', '威廉指标_WR', '威廉指标_WR1', '随机指标_STC', '相对活力指数_RVI', '相对强弱指标_RSIS', '成交额移动平均线', '平滑成交量变动率',
'成交量百分比振荡指标', '成交量乖离率', '成交量指数平滑异同移动平均线', '成交量指数平滑异同移动平均线信号线', '成交量变动速率指标',
'成交量加权平均价格', '资金流量指标_FI', '负成交量指标', '价量趋势指标_PVT移动平均线1', '价量趋势指标_PVT移动平均线2', '成交量相对强弱指标',
'平均成交量指标_AMV1', '平均成交量指标_AMV2', '成交额变异率', '威廉变异离散量', '能量潮指标_OBV', '正成交量指标', '真实货币流量',
'资金流量指标_MFI', '累积/派发振荡指标', '成交量振荡指标_VAO移动平均线1', '成交量振荡指标_VAO移动平均线2', '成交量比率_VR', '价格振荡指标_KO',
'简易波动指标_EMV'
    ]
    return df[ordered_columns]


# ====================== 提示词构建模块 ======================
def build_prompts(stock, stock_c_name, daily_data_str, quarter_data_str, LLM_TYPE):
    """完整保留原始提示词生成逻辑"""
    prompt1 = """
    你是一名资深A股市场数据分析专家，凭借深厚的专业知识和丰富的经验，运用量化技术剖析海量数据，并深度搜索挖掘互联网上相关上市公司的行业发展、公司热点、年报业绩指标，以及国际国内政治、经济、金融市场等事件的影响、相关性，为投资者提供精准的市场趋势预测和优化的投资决策建议。
    """

    prompt2 = f'请搜索互联网相关信息并详细分析股票：{stock_c_name}({stock})所给出的以下数据：\n' + daily_data_str + quarter_data_str

    if LLM_TYPE == 4:
        prompt3 = f"""请首先输出该股票{stock}的基本信息：股票中文名称、所属行业、主营业务、行业现状；
                然后利用给出的最近三十天日线数据、财务数据、公司业绩快报、技术指标数据进行详细数据分析，预测该股的短期（5天内）、中期（15天内）及中长期（30天内）走势，
                注意！每个时期都应对全部给你的数据进行分析研究，且应参考近期行业或宏观经济、热点突发事件、业绩年报的影响；
                为简洁明了，请只输出**趋势结论**,不要输出任何分析、说明的依据等内容。结论中应明确指出各时期股价走势是什么，比如'上涨'、'下跌'、'盘整'等（不要用表格形式）。短期（5天内）的输出格式是：短期@'上涨'@，中期（15天内）的输出格式是：中期@@'上涨'@@，中长期（30天内）的输出格式是：中长期@@@'上涨'@@@。
                """
    else:
        prompt3 = (f"请首先输出该股票{stock}的基本信息(1)：股票中文名称、所属行业、主营业务、行业现状；"
        f"然后利用给出的最近三十天日线数据、财务数据、公司业绩快报、技术指标数据进行详细数据分析，预测该股的短期（5天内）、中期（15天内）及中长期（30天内）走势并说明预测理由，总结该股的压力位、支撑位、成本价、主力资金介入点位、拐点、适宜买入与卖出价、K线趋势等，"
               f"注意！每个时期都应对全部给你的数据进行分析研究，且应参考近期行业或宏观经济、热点突发事件、业绩年报的影响；"
        f"输出内容格式如下：**趋势结论**(2) 结论中应明确指出各时期股价走势是什么，比如'上涨'、'下跌'、'盘整'等（不要用表格形式）；**宏观经济及行业发展**(3)；**近期热点事件**(4)。短期（5天内）的输出格式是：短期@'上涨'@，中期（15天内）的输出格式是：中期@@'上涨'@@，中长期（30天内）的输出格式是：中长期@@@'上涨'@@@。"
               f"然后是各时期的分析预测结果(5)：包括**数据观察**（日线数据、财务数据、运营经济数据、技术指标数据）和**整体情况分析** 。"
               )

    # 保留文件保存逻辑
    prompt_str = prompt1 + '\n' + prompt2 + '\n' + prompt3
    now = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = os.path.join(economic_indicators_data_path, f'{stock}_{now}_prompt.txt')
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(prompt_str)

    return prompt1,prompt2,prompt3


# ====================== 模型调用模块 ======================
def doubao_model(client,model, prompt1, prompt2, prompt3):
    """完整保留豆包模型调用逻辑"""
    completion = client.bot_chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt1},
            {"role": "user", "content": prompt2 + prompt3},
        ],
    )
    return process_completion(completion)


def deepseek_model(client,model, prompt1, prompt2, prompt3):
    """完整保留DeepSeek模型调用逻辑"""
    completion = client.bot_chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt1},
            {"role": "user", "content": prompt2},
            {"role": "user", "content": prompt3},
        ],
        max_tokens=1800
    )
    return process_completion(completion)


def process_completion(completion):
    """完整保留结果处理逻辑"""
    text = completion.choices[0].message.content
    lines = text.splitlines()
    non_empty_lines = [line for line in lines if line.strip()]
    result_text = '\n'.join(non_empty_lines)
    if completion.references is not None:
        urls = ''
        if len(completion.references) > 0:
            for reference in completion.references:
                url = reference.to_dict()['url']
                urls += url + '\n'
        result_text = result_text + '\n' + urls
    return result_text


# ====================== 消息推送模块 ======================
def send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE):
    """完整保留消息推送逻辑"""
    now = datetime.now()
    print(now.hour)
    if now.hour >= 7 and now.hour < 8:
        time_str = '晨间'
    elif now.hour >= 13 and now.hour < 15:
        time_str = '午间'
    elif now.hour >= 18 and now.hour < 20:
        time_str = '晚间'
    else:
        time_str = ''
    words = today_str + time_str + f'{stock_c_name}股票（{stock}）分析：\n' + f'使用{stock}股票最近30日日线数据、4项日频估值指标、40项季频财务数据和97种技术公式指标因子，并结合行业、经济形势，运用{model_name}分析预测后期股票走势：\n ' + report
    if PUSH_TYPE == 1:
        WxPusher.send_message(
            words,
            uids=['<uids>'],
            topic_ids=['39277'],
            token='AT_hKGG0UfwrCP7bpcsO8cbQkrc4bZ9G3RX'
        )
    return words


# ====================== 主业务逻辑 ======================
def main(stock_name1, LLM_TYPE, PUSH_TYPE):
    """完整保留主函数逻辑"""
    global words
    stock_name2 = stock_name1
    stock = stock_name1.split('.')[1]

    # 数据处理
    df, stock_c_name, pd_data = process_daily_data(stock_name2)
    df = rename_and_order_columns(df)

    # 构建数据字符串
    daily_data_str = '第一部分：股票日频数据...\n' + df.to_csv(sep=',', na_rep='nan') + '\n'
    quarter_data_str = '第二部分：股票季频财务数据\n' + pd_data.round(3).to_csv(sep=',', na_rep='nan') + '\n'

    # 构建提示词
    prompt1, prompt2, prompt3 = build_prompts(stock, stock_c_name, daily_data_str, quarter_data_str, LLM_TYPE)

    # 模型调用
    client = Ark(
        api_key=os.environ.get("ARK_API_KEY"),
        base_url="https://ark.cn-beijing.volces.com/api/v3",
    )

    # 获取今天的日期
    today = datetime.today()
    today_str = today.strftime("%Y-%m-%d")
    words = ''
    report_list = ''

    if LLM_TYPE == 1:
        model = 'bot-20250319211426-9nj6h'
        report = doubao_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
    elif LLM_TYPE == 2:
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 3:
        model = 'bot-20250319211426-9nj6h'
        report = doubao_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 4:
        model1 = 'bot-20250319211426-9nj6h'
        report1 = doubao_model(client,model1, prompt1, prompt2, prompt3)
        model2 = 'bot-20250308205415-bz4sn'
        report2 = deepseek_model(client,model2, prompt1, prompt2, prompt3)
        report = report1 + '\n' + '--------------------doubao--------------------' + '\n' + report2 + '\n' + '--------------------deepseek-------------------' + '\n'
        model_name = 'doubao' + '和' + 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE)
        elif PUSH_TYPE == 2:
            report_list = f'{stock}预测结果如下：' + '\n' + '--------------------预测结果--------------------' + '\n' + report

    print(words)
    print(report_list)

def scheduled_task():
    """定时任务入口"""
    print("开始执行定时任务...")
    number = 10  # 选股数量为10，可以根据需求修改
    stock_list = hs300_stock(number)
    print(f'推荐的股票是：{stock_list}')
    LLM_TYPE = 2  # 1表示使用doubao，2表示使用deepseek，3表示两者都使用，4表示两者都使用且合并结果并只返回预测结论
    PUSH_TYPE = 1  # 1 推送消息,2 打印消息
    start_date = '2024-01-01'
    end_date = ''
    # 止盈止损参数设置
    stop_params = {
        'stop_loss_pct': 0.03,  # 5%止损
        'stop_profit_pct': 0.5,  # 15%触发止盈
        'drawdown_pct': 0.05  # 5%回落止盈
    }
    stock_code_list = []
    for stock in stock_list:
        if stock[0] == '0':
            stock = 'sz.' + stock
        elif stock[0] == '6':
            stock = 'sh.' + stock
        elif stock[0] == '3':
            stock = 'sz.' + stock
        stock_code_list.append(stock)
    get_stock_data(stock_code_list, start_date, end_date)
    for stock in stock_list:
        if stock[0] == '0':
            benchmark_code = 'sz.' + stock
        elif stock[0] == '6':
            benchmark_code = 'sh.' + stock
        elif stock[0] == '3':
            benchmark_code = 'sz.' + stock
        stock_pool = [stock]
        GF_factors_backtest_read_csv.main(stock_pool, start_date, end_date, benchmark_code, stop_params)
        stock_code = add_suffix_1(stock)
        main(stock_code, LLM_TYPE, PUSH_TYPE)
        print(f'已分析预测完股票：{stock_code}')


# ====================== 主程序入口 ======================
if __name__ == "__main__":
    # 设置定时任务，每天上午07:00晚上6：30执行
    schedule.every().day.at("07:00").do(scheduled_task)
    # schedule.every().day.at("18:30").do(scheduled_task)

    # 立即执行一次
    scheduled_task()

    # 任务循环
    while True:
        schedule.run_pending()
        time.sleep(600)