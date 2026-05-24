import baostock as bs
import pandas as pd
import os
import sys
import re
from datetime import datetime

pd.set_option('expand_frame_repr', False)  # 当列太多时不换行
pd.set_option('display.max_rows', 5000)  # 最多显示数据的行数
# 设置不显示科学计数法，并保留两位小数
pd.set_option('display.float_format', '{:.4f}'.format)


# 1. 获取K线数据文件地址和名称
# 获取当前程序的地址
current_file = __file__
# 程序根目录地址，os.pardir：父目录
root_path = os.path.abspath(os.path.join(current_file, os.pardir, os.pardir,os.pardir))
# 目录地址
data_path = os.path.abspath(os.path.join(root_path, 'data'))
# 输入数据目录地址
input_data_path = os.path.abspath(os.path.join(data_path, 'input'))
# 输出数据目录地址
output_data_path = os.path.abspath(os.path.join(data_path, 'output'))

def query_indicators(stock):
    # 登陆系统
    lg = bs.login()
    # 1. 获取日线数据
    # 指定查询日期
    startdate = '2024-01-01'
    today = datetime.today().strftime('%Y-%m-%d')
    rs = bs.query_history_k_data_plus(stock,
                                      'date,open,high,low,close,volume,amount,turn,peTTM,pbMRQ,psTTM,pcfNcfTTM,pctChg',
                                      start_date=startdate, end_date=today,
                                      frequency="d",
                                      adjustflag="2")  # frequency 频率周期(默认为d，日k线；d=日k线、w=周、m=月、5=5分钟、15=15分钟、30=30分钟、60=60分钟k线数据)，adjustflag 复权状态(1：后复权， 2：前复权，3：不复权)

    data_list = []
    while (rs.error_code == '0') & rs.next():
        # 获取一条记录，将记录合并在一起
        data_list.append(rs.get_row_data())
    df = pd.DataFrame(data_list, columns=rs.fields)
    # 将'date'列设置为索引列
    df.index = pd.to_datetime(df.date)
    # 将'volume'列为空字符的替换为'0'
    df['volume'] = df['volume'].replace('', 0)
    # 将'amount'列为空字符的替换为'0'
    df['amount'] = df['amount'].replace('', 0)
    # 将'turn'列为空字符的替换为'0'
    df['turn'] = df['turn'].replace('', 0)
    # 将'peTTM'列为空字符的替换为'0'
    df['peTTM'] = df['peTTM'].replace('', 0)
    # 将'pbMRQ'列为空字符的替换为'0'
    df['pbMRQ'] = df['pbMRQ'].replace('', 0)
    # 将'psTTM'列为空字符的替换为'0'
    df['psTTM'] = df['psTTM'].replace('', 0)
    # 将'pcfNcfTTM'列为空字符的替换为'0'
    df['pcfNcfTTM'] = df['pcfNcfTTM'].replace('', 0)
    # 将'pctChg'列为空字符的替换为'0'
    df['pctChg'] = df['pctChg'].replace('', 0)
    df = df.fillna(0)

    # baostock取回的数据排序是从老到新，所以不须翻转数据df = df[::-1]
    df1 = df[['open', 'high', 'low', 'close', 'volume', 'turn', 'amount', 'peTTM', 'pbMRQ', 'psTTM', 'pcfNcfTTM',
              'pctChg']].copy()

    for column in df1.columns:
        df1[column] = df1[column].astype(float)

    df1['date'] = pd.to_datetime(df['date'])
    df1.reset_index(drop=True, inplace=True)
    daily_data = df1


    # 2. 获取股票名称
    rs = bs.query_stock_basic(code=stock)
    data_list = []
    while (rs.error_code == '0') & rs.next():
        # 获取一条记录，将记录合并在一起
        data_list.append(rs.get_row_data())
    result = pd.DataFrame(data_list, columns=rs.fields)
    stock_c_name = result['code_name'][0]

    # 3. 获取季频财务数据
    pd_data = pd.DataFrame()
    # 查询季频财务指标数据
    def query_data(query_func):
        profit_list = []
        for y in range(2025,2023,-1):
            for i in range(4,0,-1):
                rs_profit = query_func(code=stock, year=y, quarter=i)
                while (rs_profit.error_code == '0') & rs_profit.next():
                    profit_list.append(rs_profit.get_row_data())
                if len(profit_list) > 0:
                    break

        result_profit = pd.DataFrame(profit_list, columns=rs_profit.fields)
        return result_profit

    # 查询季频业绩数据
    def query_data_1(query_func):

        profit_list = []
        rs_profit = query_func(code=stock, start_date="2020-01-01", end_date=today)
        while (rs_profit.error_code == '0') & rs_profit.next():
            profit_list.append(rs_profit.get_row_data())

        result_profit = pd.DataFrame(profit_list, columns=rs_profit.fields)

        return result_profit.tail(1).reset_index(drop=True)

    # 季频盈利能力
    df = query_data(bs.query_profit_data)
    df = df[['roeAvg','npMargin','gpMargin','netProfit','epsTTM','MBRevenue','totalShare','liqaShare']]
    pd_data = pd.concat([pd_data, df], axis=1)  # 使用concat函数进行左右拼接


    # 季频营运能力
    df = query_data(bs.query_operation_data)
    df = df[['NRTurnRatio','NRTurnDays','INVTurnRatio','INVTurnDays','CATurnRatio','AssetTurnRatio']]
    pd_data = pd.concat([pd_data, df], axis=1)


    # 季频成长能力
    df = query_data(bs.query_growth_data)
    df = df[['YOYEquity', 'YOYAsset', 'YOYNI', 'YOYEPSBasic', 'YOYPNI']]
    pd_data = pd.concat([pd_data, df], axis=1)


    # 季频偿债能力
    df = query_data(bs.query_balance_data)
    df = df[['currentRatio','quickRatio','cashRatio','YOYLiability','liabilityToAsset','assetToEquity']]
    pd_data = pd.concat([pd_data, df], axis=1)


    # 季频现金流量
    df = query_data(bs.query_cash_flow_data)
    df = df[['CAToAsset','NCAToAsset','tangibleAssetToAsset','ebitToInterest','CFOToOR','CFOToNP','CFOToGr']]
    pd_data = pd.concat([pd_data, df], axis=1)


    # 季频杜邦指数
    df = query_data(bs.query_dupont_data)
    df = df[['dupontROE','dupontAssetStoEquity','dupontAssetTurn','dupontPnitoni','dupontNitogr','dupontTaxBurden','dupontIntburden','dupontEbittogr']]
    pd_data = pd.concat([pd_data, df], axis=1)


    # 季频业绩预告
    df = query_data_1(bs.query_forecast_report)
    df = df[['profitForcastType','profitForcastAbstract','profitForcastChgPctUp','profitForcastChgPctDwn']]
    pd_data = pd.concat([pd_data, df], axis=1)
    # 数值转换处理
    pd_data = pd_data.replace('', '0')  # 将空字符串替换为 0
    def convert_non_chinese_columns_to_float(df):
        # 定义一个正则表达式模式，用于匹配中文字符
        chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
        for col in df.columns:
            # 检查该列是否包含中文字符
            if not any(chinese_pattern.search(str(val)) for val in df[col].dropna()):
                try:
                    # 尝试将该列转换为 float 类型
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                except ValueError:
                    # 若转换失败，跳过该列
                    continue
        return df

    pd_data = convert_non_chinese_columns_to_float(pd_data)
    pd_data = pd_data.round(3)

    pd_data.columns = ['净资产收益率(平均)','销售净利率','销售毛利率','净利润(元)','每股收益','主营营业收入(元)','总股本','流通股本',
                       '应收账款周转率(次)','应收账款周转天数(天)','存货周转率(次)','存货周转天数(天)','流动资产周转率(次)','总资产周转率',
                       '净资产同比增长率','总资产同比增长率','净利润同比增长率','基本每股收益同比增长率','归属母公司股东净利润同比增长率',
                       '流动比率','速动比率','现金比率','总负债同比增长率','资产负债率','权益乘数',
                       '流动资产除以总资产','非流动资产除以总资产','有形资产除以总资产','已获利息倍数','经营活动产生的现金流量净额除以营业收入','经营性现金净流量除以净利润','经营性现金净流量除以营业总收入',
                       '净资产收益率','权益乘数(反映企业财务杠杆效应强弱和财务风险)','总资产周转率(反映企业资产管理效率的指标)','归属母公司股东的净利润/净利润','净利润/营业总收入','净利润/利润总额','利润总额/息税前利润','息税前利润/营业总收入',
                       '业绩预告类型','业绩预告摘要','预告归属于母公司的净利润增长上限(%)','预告归属于母公司的净利润增长下限(%)']


    # 登出系统
    bs.logout()

    return daily_data, stock_c_name, pd_data

if __name__ == '__main__':
    # stock = str(sys.argv[1])  # 从命令行参数获取股票代码--python text.py 000722.SZ
    stock = 'sz.300402'
    query_indicators(stock)