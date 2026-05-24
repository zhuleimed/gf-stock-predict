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
# import GF_factors_backtest_read_csv
import GF_factors_backtest_read_csv_01
import baostock as bs

# ====================== 全局配置 ======================
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', None)

current_file = __file__
current_path = os.path.abspath(os.path.join(current_file, os.pardir))
economic_indicators_data_path = os.path.abspath(os.path.join(current_path, 'economic_data'))
stock_data_path = os.path.abspath(os.path.join(current_path, 'stock_data'))
output_path = os.path.abspath(os.path.join(current_path, 'output', 'LLM_reports'))

# 沪深500指数股代码列表
stock_code_list = ['688301', '603290', '002507', '002261', '003031', '300573', '002673', '600563', '002984', '300251',
                   '600062', '601666', '600673', '601928', '300002', '600528', '603529', '002085', '000021', '000723',
                   '300558', '688777', '000878', '301498', '601965', '688361', '300017', '002436', '600765', '688172',
                   '600699', '000932', '600754', '603712', '300070', '300146', '600361', '600157', '000539', '300054',
                   '600737', '002625', '600606', '603939', '603786', '601717', '002414', '600598', '600118', '600021',
                   '000683', '600895', '002558', '600380', '300118', '601179', '600155', '300748', '603596', '300803',
                   '000403', '600095', '002608', '002557', '600258', '601399', '688005', '601858', '000426', '002532',
                   '603000', '600535', '601880', '300207', '002926', '603868', '002203', '002152', '688772', '002202',
                   '600977', '000629', '688220', '603605', '000898', '002472', '000559', '002432', '688032', '002821',
                   '601555', '002429', '600901', '600583', '601108', '600516', '600369', '002531', '002373', '000733',
                   '301236', '002008', '000039', '000423', '600486', '002294', '000623', '688248', '600885', '600109',
                   '688819', '688281', '601118', '601665', '601212', '600325', '002430', '601198', '600871', '600998',
                   '002080', '000519', '603077', '603893', '601155', '603816', '603658', '600970', '000967', '600859',
                   '600096', '002595', '000883', '002078', '600580', '601216', '600208', '688297', '300487', '000831',
                   '002372', '688520', '600056', '002683', '600418', '300676', '603650', '688120', '600483', '688425',
                   '600298', '300003', '000027', '600316', '300601', '002500', '600032', '002939', '603087', '600079',
                   '001227', '002268', '600763', '603341', '688249', '002423', '603486', '001203', '600500', '603885',
                   '300476', '002064', '688778', '301358', '603228', '600582', '600956', '002368', '603707', '600549',
                   '601966', '300567', '600927', '600879', '601696', '002273', '300136', '600008', '600959', '688052',
                   '002195', '002517', '002738', '300395', '688567', '600867', '300339', '600129', '603345', '300009',
                   '603456', '601162', '301308', '603185', '300140', '688047', '002384', '688065', '002353', '002958',
                   '600521', '600906', '603979', '002138', '002607', '688475', '603556', '601231', '600909', '300144',
                   '600170', '600872', '000998', '601577', '601098', '300866', '600739', '603338', '301165', '002572',
                   '600546', '601992', '601128', '601228', '600295', '688153', '600499', '300142', '603688', '603379',
                   '688017', '601990', '600126', '600352', '601001', '002841', '300012', '600348', '688114', '688536',
                   '000988', '603568', '600820', '688349', '600612', '002299', '300919', '603160', '689009', '000400',
                   '000636', '000401', '601156', '002408', '603899', '600339', '601233', '002850', '600884', '688521',
                   '000785', '603858', '000959', '603056', '601016', '600995', '600704', '688331', '600688', '002465',
                   '000887', '603728', '600720', '002385', '003022', '600839', '600566', '603606', '002487', '603179',
                   '002185', '000155', '002867', '003035', '601866', '002603', '600329', '002056', '002407', '601099',
                   '300888', '603225', '002739', '600511', '600487', '600038', '601456', '300957', '000050', '300699',
                   '688122', '600007', '601568', '002670', '000997', '000563', '600177', '600416', '002756', '601958',
                   '600578', '688363', '002065', '002653', '600435', '688295', '601168', '300763', '002409', '002439',
                   '600968', '600271', '002318', '600862', '603927', '688516', '688072', '601918', '600642', '300751',
                   '000739', '688234', '688375', '000032', '600497', '601158', '001286', '000537', '600392', '000703',
                   '002410', '300212', '300765', '600637', '600928', '600390', '002025', '002240', '600282', '688099',
                   '000960', '601997', '000783', '002155', '000729', '300223', '600816', '603589', '600707', '300383',
                   '688002', '000830', '688525', '603883', '300724', '002444', '600863', '603737', '600312', '301267',
                   '600498', '000778', '300037', '601608', '600663', '601106', '002508', '605358', '002281', '603129',
                   '601991', '601933', '600848', '688538', '601611', '002120', '600755', '002966', '688276', '300390',
                   '600143', '600801', '603156', '300001', '002568', '603298', '688563', '302132', '002340', '603233',
                   '600378', '300529', '002945', '000937', '002262', '002624', '000750', '688617', '600098', '000728',
                   '300474', '300073', '000598', '688469', '600988', '000591', '000893', '002563', '600141', '002044',
                   '601061', '600517', '002019', '688578', '002223', '688213', '601000', '688180', '002831', '000818',
                   '300496', '601598', '600685', '603826', '000009', '002128', '600132', '300604', '300373', '000034',
                   '688385', '000060', '600004', '600373', '300595', '603882', '000987', '000921', '688188', '600536',
                   '000738', '600925', '600655', '688561', '000066', '300677', '002156', '000958', '002266', '002153',
                   '600398', '600529', '600166', '601567', '600808', '300024', '002797', '600873', '601636', '300285',
                   '601615', '002690', '688278', '600764', '000825', '600131', '601139', '600350', '688390', '600153',
                   '002244', '000513', '000709', '300058', '603444', '601019', '301301', '600299', '688387', '600060']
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
        f"输出内容格式如下：趋势结论(2) 结论中应明确指出各时期股价走势是什么，比如'上涨'、'下跌'、'盘整'等（不要用表格形式）；宏观经济及行业发展(3)；近期热点事件(4)。短期（5天内）的输出格式是：短期--'上涨'，中期（15天内）的输出格式是：中期--'上涨'，中长期（30天内）的输出格式是：中长期--'上涨'。"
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
def send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time):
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
    # if PUSH_TYPE == 1:
    #     WxPusher.send_message(
    #         words,
    #         uids=['<uids>'],
    #         topic_ids=['39277'],
    #         token='AT_hKGG0UfwrCP7bpcsO8cbQkrc4bZ9G3RX'
    #     )

    if PUSH_TYPE == 1:
        # 创建保存目录
        today = datetime.today().strftime("%Y%m%d")
        sub_dir_name = f"{today}_{task_time.replace(':', '_')}"
        save_dir = os.path.join(output_path, sub_dir_name)
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # 生成文件名
        file_name = f"{stock}.txt"
        file_path = os.path.join(save_dir, file_name)

        # 保存文件
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(words)

    return words


# ====================== 主业务逻辑 ======================
def main(stock_name1, LLM_TYPE, PUSH_TYPE, task_time):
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
        model = 'bot-20250618151324-w94r9'
        report = doubao_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
    elif LLM_TYPE == 2:
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 3:
        model = 'bot-20250618151324-w94r9'
        report = doubao_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'doubao'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------doubao--------------------' + '\n'
        model = 'bot-20250308205415-bz4sn'
        report = deepseek_model(client,model, prompt1, prompt2, prompt3)
        model_name = 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time)
        elif PUSH_TYPE == 2:
            report_list = report_list + report + '\n' + '--------------------deepseek--------------------' + '\n'
    elif LLM_TYPE == 4:
        model1 = 'bot-20250618151324-w94r9'
        report1 = doubao_model(client,model1, prompt1, prompt2, prompt3)
        model2 = 'bot-20250308205415-bz4sn'
        report2 = deepseek_model(client,model2, prompt1, prompt2, prompt3)
        report = report1 + '\n' + '--------------------doubao--------------------' + '\n' + report2 + '\n' + '--------------------deepseek-------------------' + '\n'
        model_name = 'doubao' + '和' + 'deepseek'
        if PUSH_TYPE == 1:
            words = send_message(report, today_str, model_name, stock, stock_c_name, PUSH_TYPE, task_time)
        elif PUSH_TYPE == 2:
            report_list = f'{stock}预测结果如下：' + '\n' + '--------------------预测结果--------------------' + '\n' + report

    #print(words)
    print(report_list)

def scheduled_task(task_time):
    """定时任务入口"""
    print("开始执行定时任务...")
    number = 10  # 选股数量为10，可以根据需求修改
    stock_list = hs300_stock(number)
    print(f'推荐的股票是：{stock_list}')
    LLM_TYPE = 1  # 1表示使用doubao，2表示使用deepseek，3表示两者都使用，4表示两者都使用且合并结果并只返回预测结论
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

    # 创建空的DataFrame，指定列名
    df = pd.DataFrame(columns=['stock', 'end_date', 'module_name', 'best_stage_return'])
    for stock in stock_list:
        if stock[0] == '0':
            benchmark_code = 'sz.' + stock
        elif stock[0] == '6':
            benchmark_code = 'sh.' + stock
        elif stock[0] == '3':
            benchmark_code = 'sz.' + stock
        stock_pool = [stock]
        stage_end_date, best_stage_return, best_module_name, benchmark_return = GF_factors_backtest_read_csv_01.main(stock_pool, start_date, end_date, benchmark_code, stop_params)
        stage_end_date = pd.to_datetime(stage_end_date).strftime("%Y-%m-%d")
        new_row = pd.DataFrame([{'stock': stock, 'end_date': stage_end_date, 'module_name': best_module_name,
                                 'best_stage_return': best_stage_return, 'benchmark_return': benchmark_return}])
        df = pd.concat([df, new_row], ignore_index=True)

        stock_code = add_suffix_1(stock)
        main(stock_code, LLM_TYPE, PUSH_TYPE, task_time)
        print(f'已分析预测完股票：{stock_code}')

    # 获取当前时间
    current_time = datetime.now().strftime("%Y%m%d-%H")
    current_file = __file__
    current_path = os.path.abspath(os.path.join(current_file, os.pardir))
    total_best_path = os.path.abspath(os.path.join(current_path, 'output', 'total_best_return_files'))
    df.to_csv(os.path.join(total_best_path,
                           f'To_{stage_end_date}_best_return_{current_time}_backtest.csv'),
              index=False)


# ====================== 主程序入口 ======================
if __name__ == "__main__":
    # 设置定时任务，每天上午06:00晚上6：30执行
    schedule.every().day.at("06:00").do(scheduled_task, task_time="06:00")
    # schedule.every().day.at("18:30").do(scheduled_task)

    # 立即执行一次
    scheduled_task(task_time="15:35")

    # 任务循环
    while True:
        schedule.run_pending()
        time.sleep(600)