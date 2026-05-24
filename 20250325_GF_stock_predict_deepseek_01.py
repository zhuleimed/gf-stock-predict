import os
import re
import time
import schedule
import ast
import sys
import pandas as pd
from volcenginesdkarkruntime import Ark
import GF_factors_count  # 导入自定义的股票数据处理函数
import query_profit  # 导入查询股票财务数据函数
import datetime
from wxpusher import WxPusher  # 导入WxPusher库

pd.set_option('expand_frame_repr', False)  # 当列太多时不换行
pd.set_option('display.max_rows', 5000)  # 最多显示数据的行数
pd.set_option('display.max_columns', None)  # 强制显示所有列

# 获取K线数据文件地址和名称
current_file = __file__
current_path = os.path.abspath(os.path.join(current_file, os.pardir))
economic_indicators_data_path = os.path.abspath(os.path.join(current_path, 'economic_data'))

# 股票读取数据
def add_suffix_1(stock_name1):
    """
    根据股票代码的首位数字添加相应的后缀
    :param stock_code: 6位股票代码
    :return: 带前缀的股票代码
    """
    first_digit = stock_name1[0]
    if first_digit in ['0', '3']:
        return 'sz.' + stock_name1
    elif first_digit == '6':
        return 'sh.' + stock_name1
    elif first_digit == '8':
        return 'bj.' + stock_name1

def main(stock_name1, LLM_TYPE, PUSH_TYPE):

    global words
    stock_name2 = stock_name1 # 带前缀的股票代码
    stock = stock_name1.split('.')[1]  # 6位数字的股票代码
    daily_data, stock_c_name, pd_data  = query_profit.query_indicators(stock_name2)  # 获取股票日线数据和季频财务数据
    df_orign = daily_data.fillna(0)
    df = GF_factors_count.GF_stock(df_orign)  # 股票技术指标公式数据处理
    df = df.dropna(axis=1, how='all')  # 删除全为nan的列
    columns_to_concat = df_orign[['date', 'peTTM', 'pbMRQ', 'psTTM', 'pcfNcfTTM']]
    df = pd.concat([df, columns_to_concat], axis=1)
    df = df.tail(30)

    df.reset_index(drop=True, inplace=True)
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
    df.rename(columns=new_columns, inplace=True)  # 重命名列名
    df = df[['日期', '开盘价', '最高价', '最低价', '收盘价', '成交量', '换手率', '成交额', '涨跌幅', '滚动市盈率', '市净率', '滚动市销率', '滚动市现率',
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
'简易波动指标_EMV']]

    daily_data_str = df.to_csv(sep=',', na_rep='nan')  # 将 DataFrame 转换为 CSV 格式的字符串
    daily_data_str = '第一部分：股票日频数据(含最近30日日K线数据、估值指标、技术指标公式数据)\n' + daily_data_str + '\n'

    # 获取股票季频财务数据
    pd_data = pd_data.round(3)
    quarter_data_str = pd_data.to_csv(sep=',', na_rep='nan')  # 将 DataFrame 转换为 CSV 格式的字符串
    quarter_data_str = '第二部分：股票季频财务数据\n' + quarter_data_str + '\n'

    # 今天的日期
    today = datetime.date.today()
    # 转换为年月日的字符串格式
    today_str = today.strftime("%Y年%m月%d日")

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

    # 将data_str保存到文本文件
    prompt_str = prompt1 + '\n' + prompt2 + '\n' + prompt3
    now = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = os.path.join(economic_indicators_data_path, f'{stock}_{now}_prompt.txt')
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(prompt_str)

    prompt = prompt2 + prompt3

    print('--------------------以下是分析预测结果--------------------')


    def doubao_model(model):
        client = Ark(
            api_key=os.environ.get("ARK_API_KEY"),
            base_url="https://ark.cn-beijing.volces.com/api/v3",
        )
        completion = client.bot_chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt1},
                {"role": "user", "content": prompt},
            ],
        )
        # 单轮输出
        text = completion.choices[0].message.content
        # 按行分割文本
        lines = text.splitlines()
        # 过滤掉空行
        non_empty_lines = [line for line in lines if line.strip()]
        # 重新组合成文本
        result_text = '\n'.join(non_empty_lines)
        if completion.references is not None:
            urls = ''
            if len(completion.references) > 0:
                for reference in completion.references:
                    url = reference.to_dict()['url']
                    urls += url + '\n'
            result_text = result_text + '\n' + urls

        return result_text

    def deepseek_model(model):
        # client = Ark(api_key=os.environ.get("ARK_API_KEY"))
        client = Ark(
            api_key=os.environ.get("ARK_API_KEY"),
            base_url="https://ark.cn-beijing.volces.com/api/v3",
        )
        completion = client.bot_chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt1},
                {"role": "user", "content": prompt2},
                {"role": "user", "content": prompt3},
            ],
            max_tokens=1800,

        )
        # 单轮输出
        text = completion.choices[0].message.content
        # 按行分割文本
        lines = text.splitlines()
        # 过滤掉空行
        non_empty_lines = [line for line in lines if line.strip()]
        # 重新组合成文本
        result_text = '\n'.join(non_empty_lines)
        if completion.references is not None:
            urls = ''
            if len(completion.references) > 0:
                for reference in completion.references:
                    url = reference.to_dict()['url']
                    urls += url + '\n'
            result_text = result_text + '\n' + urls

        return result_text

    def send_message(report, today_str, model_name, stock):
        words = today_str + '的股票分析：' + f'使用{stock_name1}股票最近30日日线数据、97种技术公式指标、4项日频估值指标、40项季频财务数据，并结合行业、经济形势，运用{model_name}分析预测后期股票走势：\n ' + report
        WxPusher.send_message(words,
                              uids=['<uids>'],
                              topic_ids=['28339'],
                              token='AT_hKGG0UfwrCP7bpcsO8cbQkrc4bZ9G3RX')

        return words

    # 获取今天的日期
    today = datetime.datetime.today()
    today_str = today.strftime("%Y-%m-%d")

    words = ''
    report_list = ''

    if LLM_TYPE == 1:
        model = 'bot-20250319211426-9nj6h'
        report = doubao_model(model)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
    elif LLM_TYPE == 2:
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(model)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 3:
        model = 'bot-20250319211426-9nj6h'
        report = doubao_model(model)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(model)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 4:
        model1 = 'bot-20250319211426-9nj6h'
        report1 = doubao_model(model1)
        model2 = 'bot-20250308205415-bz4sn'
        report2 = deepseek_model(model2)
        report = report1 + '\n' + '--------------------doubao--------------------' + '\n' + report2 + '\n' + '--------------------deepseek-------------------' + '\n'
        model_name = 'doubao' + '和' + 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock)
        elif PUSH_TYPE == 2:
            report_list = f'{stock}预测结果如下：' + '\n' + '--------------------预测结果--------------------' + '\n' + report

    print(words)
    print(report_list)

def deepseek_stock(input_strategy, model_ID):
    client = Ark(
        api_key=os.environ.get("ARK_API_KEY"),
        base_url="https://ark.cn-beijing.volces.com/api/v3",
    )
    completion = client.bot_chat.completions.create(
        model=model_ID,
        messages=[
            {"role": "user", "content": input_strategy},

        ],
    )
    # 单轮输出
    text = completion.choices[0].message.content

    return text

if __name__ == "__main__":
    # 获取用户输入的策略
    try:
        with open(os.path.join(economic_indicators_data_path, 'stock_strategy.txt'), 'r', encoding='utf-8') as file:
            input_strategy = file.readline().strip()

    except FileNotFoundError:
        print("错误：未找到文件 'stock_strategy.txt'。")
    except Exception as e:
        print(f"错误：发生未知错误 {e}。")

    input_strategy = f'请推荐{input_strategy}的股票。'
    print(f'请DeepSeek答复：{input_strategy}')

    model_ID = 'bot-20250325090422-xwzzx'

    LLM_TYPE = 1  # 1表示使用doubao，2表示使用deepseek，3表示两者都使用，4表示两者都使用且合并结果并只返回预测结论
    PUSH_TYPE = 2  # 1 推送消息,2 打印消息
    stock_list = deepseek_stock(input_strategy, model_ID)
    print(f'推荐的股票是：{stock_list}。')
    stock_list = ast.literal_eval(stock_list)
    for stock in stock_list:
        stock = add_suffix_1(stock)
        main(stock, LLM_TYPE, PUSH_TYPE)
        print(f'已分析预测完股票：{stock}。')