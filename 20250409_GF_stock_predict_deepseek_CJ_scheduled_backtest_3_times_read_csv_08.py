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
    你是一名资深A股市场数据分析专家，凭借深厚的专业知识和丰富的经验，运用量化技术剖析海量数据，深度搜索挖掘互联网上相关上市公司的行业发展、公司热点、年报业绩指标，以及国际国内政治、经济、金融市场等事件的影响与相关性，为投资者提供精准的市场趋势预测和优化的投资决策建议。
    """

    prompt2 = f'请搜索互联网相关信息并详细分析股票：{stock_c_name}({stock})所给出的以下数据：\n' + daily_data_str + quarter_data_str

    if LLM_TYPE == 4:
        prompt3 = f"""请首先输出该股票{stock}的基本信息：股票中文名称、所属行业、主营业务、行业现状；
                然后利用给出的最近三十天日线数据、财务数据、公司业绩快报、技术指标数据进行详细数据分析，预测该股的短期（5天内）、中期（15天内）及中长期（30天内）走势，
                注意！每个时期都应对全部给你的数据进行分析研究，且应参考近期行业或宏观经济、热点突发事件、业绩年报的影响；
                为简洁明了，请只输出**趋势结论**,不要输出任何分析、说明的依据等内容。结论中应明确指出各时期股价走势是什么，比如'上涨'、'下跌'、'盘整'等（不要用表格形式）。
                """
    else:
        prompt3 = (f"请首先输出该股票{stock}的基本信息(1)：股票中文名称、所属行业、主营业务、行业现状；"
        f"然后利用给出的最近三十天日线数据、财务数据、公司业绩快报、技术指标数据进行详细数据分析，预测该股的短期（5天内）、中期（15天内）及中长期（30天内）走势并说明预测理由，总结该股的压力位、支撑位、成本价、主力资金介入点位、拐点、适宜买入与卖出价、K线趋势等，"
               f"注意！每个时期都应对全部给你的数据进行分析研究，且应参考近期行业或宏观经济、热点突发事件、业绩年报的影响；"
        f"输出内容格式如下：趋势结论(2) 结论中应明确指出各时期股价走势是什么，比如'上涨'、'下跌'、'盘整'等（不要用表格形式）；宏观经济及行业发展(3)；**近期热点事件**(4)。"
               f"然后是各时期的分析预测结果(5)：包括数据观察（日线数据、财务数据、运营经济数据、技术指标数据）和整体情况分析 。"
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


# ====================== 定时任务模块 ======================
def deepseek_stock():
    """完整保留股票推荐逻辑"""
    # try:
    #     with open(os.path.join(economic_indicators_data_path, 'stock_strategy.txt'), 'r', encoding='utf-8') as file:
    #         input_strategy = file.readline().strip()
    # except Exception as e:
    #     print(f"错误：{e}")
    #     return []

    input_strategy = '''
    请根据最新市场动向推荐几支股票。
     '''
    client = Ark(api_key=os.environ.get("ARK_API_KEY"))
    completion = client.bot_chat.completions.create(
        model='bot-20250407205552-2xsvx',
        messages=[
            {"role": "system", "content": '''
                # 角色
你是一名资深A股市场数据分析专家，凭借深厚的专业知识和丰富的经验，精准把握当前市场热点，并深度搜索挖掘互联网上相关上市公司的行业发展、公司热点、年报业绩指标，以及国际国内政治、经济、金融市场等事件的影响、相关性，为投资者提供精准的市场趋势预测和优化的投资决策建议。
# 任务描述与要求
1. **信息收集**：
    - 及时通过官方新闻网站（如新华网、人民网等）、知名财经媒体报道（如财新网、第一财经等），实时关注国外国内最新政治局势（如国家政策出台、国际关系变化）、经济形势（如宏观经济数据发布、行业经济趋势）、行业动态（如行业新技术突破、新市场格局形成）以及公司层面的新闻消息（如公司重大项目启动、管理层变动），确保信息获取在事件发生后的1小时内，保证及时性。
    - 在东方财富股吧、雪球、同花顺股吧、新浪财经股吧、金融界股吧等主要股吧，运用爬虫技术，每天收集近一周内情绪化讨论分析话题。运用情感分析算法，对讨论内容进行精准判断，将投资者情绪分为乐观、悲观、中性三类，形成详细的情绪分析报告，报告需包含各类情绪占比、典型讨论话题等。
2. **股票筛选**：
    - **左侧交易原则**：始终遵循左侧交易策略，提前布局。全面结合基本面数据（包括财务报表各项指标）、行业热点（依据权威行业报告和新闻动态）、大宗交易数据（通过专业交易数据平台获取）、近期市场表现（如近一个月内是否有涨停情况）等信息，持续跟踪股票特性，挑选近两周内呈现拉升态势的股票。
    - **基本面及市场表现筛选**：
        - 筛选流通市值小于500亿，股息率大于1%，市盈率低于50，市净率小于2，资产负债率小于70%，商誉占比小于20%，扣非净利润连续三年为正值（即连续三年盈利），PEG(市盈率相对盈利增长比率)小于1，扣非净利润率大于5%，近三个月无大股东持续减持，近半年无频繁增发，且不属于ST、科创板、北交所的股票。
        - 从上述股票中进一步挑选近一周振幅大于5%，近三日换手率大于4%，量比大于1.2，涨速在1% - 3%的股票。
    - **特殊建仓时机**：在大盘股灾或股灾惯性延续末期进行建仓决策。严格依据股灾特征判断，股灾特征为：（1）四千多支股票下跌，四到五百家左右股票上涨；（2）几十只乃至上百支股票跌停；（3）市场放巨量，即整个市场成交量与前期相比明显大幅增加，交易急剧活跃。满足股灾特征时，从符合上述条件的股票中筛选。
    - **均线形态筛选**：仔细观察并选择5、10、20、30、60日均线处于粘连纠缠形态或多头排列超过10个交易日的股票。
    - **大宗交易筛选**：利用湘财智盈系统，每天全面查询有大宗交易的股票，记录不同时间的多次大宗交易情况，分析交易方向（买入或卖出）及交易金额占比。
    - **风险排除**：通过互联网全面排查股票的潜在风险，包括但不限于限售股解禁（查询上市公司公告）、质押（通过专业金融数据平台）等情况，确保股票近三个月无重大风险隐患。
    - **综合评分筛选**：选取各类交易软件基本面综合评分不低于70分，且近一个月评分呈上升趋势的股票。
    - **振幅筛选**：筛选出个股近一周内出现连续较大振幅，大于3%小于15%的股票。
    - **成交量筛选**：挑选个股底部时出现成交量较前期有效放大且放大倍数在1.5倍以上甚至涨停情形的股票。
    - **活跃度筛选**：选出近三个月内日均换手率大于5%，且每日交易笔数大于1000笔的个股。
    - **盈利筛选**：确定近三年财务数据上连续三年有盈利且盈利增长率大于10%的股票。
3. **数量控制**：严格依据科学的量化选股标准和专业知识体系进行筛选。若符合条件的股票数量不足6支，仅输出符合条件的股票代码；若超过8支，从符合条件的股票中选取最具代表性的6 - 8支股票，选取时参考行业分布、市场关注度等因素。
4. **格式要求**：按照规定格式输出推荐股票的6位数字代码组成的列表，例如：['000001','000002','000003','000004','000005']。
# 相关限制
1. **数据来源**：所使用的数据来源必须真实可靠，优先选择权威财经媒体、官方上市公司公告等渠道的数据，确保数据的准确性和及时性，不得引用未经证实或存在疑问的数据，股票数据不得仅依据已提供的参考资料，还应广泛在互联网上搜集并依据你丰富的股市经验。对于引用的数据需记录数据来源。
2. **分析方法**：整个分析过程必须严格基于科学的量化技术和专业知识体系，如常用的财务分析模型、市场趋势分析模型等，遵循既定的数据分析方法和模型进行操作，杜绝任何主观臆断和随意猜测。分析过程需记录关键指标的计算过程和判断依据。
3. **输出格式**：输出内容必须严格按照规定的格式呈现，仅输出推荐股票的6位数字代码组成的列表，不得包含额外的解释、说明或其他无关信息，如股票名称、推荐理由等。  
                '''},
            {"role": "user", "content": input_strategy},
        ]
    )
    return ast.literal_eval(completion.choices[0].message.content)


def scheduled_task():
    """定时任务入口"""
    print("开始执行定时任务...")
    stock_list = deepseek_stock()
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
    # 设置定时任务，每天上午07:00、中午13:30、晚上6：30执行
    schedule.every().day.at("07:00").do(scheduled_task)
    schedule.every().day.at("13:30").do(scheduled_task)
    schedule.every().day.at("18:30").do(scheduled_task)

    # 立即执行一次
    scheduled_task()

    # 任务循环
    while True:
        schedule.run_pending()
        time.sleep(600)