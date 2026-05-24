import pandas as pd
import numpy as np
from GF_factors import *  # 导入GF_factors中定义的工具函数

# -------------------------- DPO指标 --------------------------
def DPO_signal(table):
    N = 20
    table['DPO'] = DPO(table['close'], N)
    # 信号规则：DPO上穿0线买入，下穿0线卖出
    table['DPO_signal'] = 0
    table.loc[(table['DPO'].shift(1) < 0) & (table['DPO'] > 0), 'DPO_signal'] = 1   # 买入信号
    table.loc[(table['DPO'].shift(1) > 0) & (table['DPO'] < 0), 'DPO_signal'] = -1  # 卖出信号
    return table

# -------------------------- ER指标 --------------------------
def ER_signal(table):
    N = 20
    bull_power, bear_power = ER(table['close'], table['high'], table['low'], N)
    # 信号规则：BearPower上穿0买入，BullPower下穿0卖出
    table['ER_signal'] = 0
    table.loc[(bear_power.shift(1) < 0) & (bear_power > 0), 'ER_signal'] = 1    # 买入
    table.loc[(bull_power.shift(1) > 0) & (bull_power < 0), 'ER_signal'] = -1   # 卖出
    return table

# -------------------------- TII指标 --------------------------
def TII_signal(table):
    N1, M, N2 = 40, 20, 9  # M = N1//2 +1
    table['TII'] = TII(table['close'], N1, M, N2)
    table['TII_signal'] = 0
    # 信号规则：TII上穿信号线买入，下穿信号线卖出
    tii_signal = EMA(table['TII'], N2)  # 信号线=TII的EMA
    tii_signal = pd.Series(tii_signal, index=table.index)
    table.loc[(table['TII'].shift(1) < tii_signal.shift(1)) & (table['TII'] > tii_signal), 'TII_signal'] = 1
    table.loc[(table['TII'].shift(1) > tii_signal.shift(1)) & (table['TII'] < tii_signal), 'TII_signal'] = -1
    return table

# -------------------------- PO指标 --------------------------
def PO_signal(table):
    N1, N2 = 9, 26
    table['PO'] = PO(table['close'], N1, N2)
    # 信号规则：PO上穿0买入，下穿0卖出
    table['PO_signal'] = 0
    table.loc[(table['PO'].shift(1) < 0) & (table['PO'] > 0), 'PO_signal'] = 1
    table.loc[(table['PO'].shift(1) > 0) & (table['PO'] < 0), 'PO_signal'] = -1
    return table

# -------------------------- MADisplaced指标 --------------------------
def MADisplaced_signal(table):
    N, M = 20, 10
    table['MADisplaced'] = MADisplaced(table['close'], N, M)
    # 信号规则：收盘价上穿MADisplaced买入，下穿卖出
    table['MADisplaced_signal'] = 0
    table.loc[(table['close'].shift(1) < table['MADisplaced'].shift(1)) &
             (table['close'] > table['MADisplaced']), 'MADisplaced_signal'] = 1
    table.loc[(table['close'].shift(1) > table['MADisplaced'].shift(1)) &
             (table['close'] < table['MADisplaced']), 'MADisplaced_signal'] = -1
    return table

# -------------------------- T3指标 --------------------------
def T3_signal(table, N=20, VA=0.7):
    table['T3'] = T3(table['close'], N, VA)
    table['T3_signal'] = 0
    # 收盘价上穿T3买入，下穿卖出
    table.loc[(table['close'].shift(1) < table['T3'].shift(1)) &
             (table['close'] > table['T3']), 'T3_signal'] = 1
    table.loc[(table['close'].shift(1) > table['T3'].shift(1)) &
             (table['close'] < table['T3']), 'T3_signal'] = -1
    return table

# -------------------------- POS指标 --------------------------
def POS_signal(table, N=100):
    pos = POS(table['close'], N)
    table['POS_signal'] = 0
    pos = pd.Series(pos, index=table.index)
    # POS上穿80买入，下穿20卖出
    table.loc[(pos.shift(1) < 80) & (pos >= 80), 'POS_signal'] = 1
    table.loc[(pos.shift(1) > 20) & (pos <= 20), 'POS_signal'] = -1
    return table

# -------------------------- PAC指标 --------------------------
def PAC_signal(table, N1=20, N2=20):
    upper, lower = PAC(table['high'], table['low'], N1, N2)
    table['PAC_signal'] = 0
    # 收盘价突破上轨买入，突破下轨卖出
    table.loc[(table['close'] > upper), 'PAC_signal'] = 1
    table.loc[(table['close'] < lower), 'PAC_signal'] = -1
    return table

# -------------------------- ADTM指标 --------------------------
def ADTM_signal(table, N=20):
    adtm = ADTM(table['open'], table['high'], table['low'], N)
    table['ADTM_signal'] = 0
    adtm = pd.Series(adtm, index=table.index)
    # ADTM上穿0.5买入，下穿-0.5卖出
    table.loc[(adtm.shift(1) < 0.5) & (adtm >= 0.5), 'ADTM_signal'] = 1
    table.loc[(adtm.shift(1) > -0.5) & (adtm <= -0.5), 'ADTM_signal'] = -1
    return table

# -------------------------- ZLMACD指标 --------------------------
def ZLMACD_signal(table, N1=20, N2=100):
    zlmacd = ZLMACD(table['close'], N1, N2)
    table['ZLMACD_signal'] = 0
    zlmacd = pd.Series(zlmacd, index=table.index)
    # ZLMACD上穿0买入，下穿0卖出
    table.loc[(zlmacd.shift(1) < 0) & (zlmacd >= 0), 'ZLMACD_signal'] = 1
    table.loc[(zlmacd.shift(1) > 0) & (zlmacd <= 0), 'ZLMACD_signal'] = -1
    return table

# -------------------------- TMA指标 --------------------------
def TMA_signal(table, N=20):
    tma = TMA(table['close'], N)
    table['TMA_signal'] = 0
    tma = pd.Series(tma, index=table.index)
    # 收盘价上穿TMA买入，下穿卖出
    table.loc[(table['close'].shift(1) < tma.shift(1)) &
             (table['close'] > tma), 'TMA_signal'] = 1
    table.loc[(table['close'].shift(1) > tma.shift(1)) &
             (table['close'] < tma), 'TMA_signal'] = -1
    return table

# -------------------------- TYP指标 --------------------------
def TYP_signal(table, N1=10, N2=30):
    typma1, typma2 = TYP(table['close'], table['high'], table['low'], N1, N2)
    table['TYP_signal'] = 0
    typma1 = pd.Series(typma1, index=table.index)
    typma2 = pd.Series(typma2, index=table.index)
    # TYPMA1上穿TYPMA2买入，下穿卖出
    table.loc[(typma1.shift(1) < typma2.shift(1)) &
             (typma1 > typma2), 'TYP_signal'] = 1
    table.loc[(typma1.shift(1) > typma2.shift(1)) &
             (typma1 < typma2), 'TYP_signal'] = -1
    return table

# -------------------------- KDJD指标 --------------------------
def KDJD_signal(table, N=20, M=60):
    k, d = KDJD(table['close'], table['high'], table['low'], N, M)
    table['KDJD_signal'] = 0
    d = pd.Series(d, index=table.index)
    # D上穿70买入，下穿30卖出
    table.loc[(d.shift(1) < 70) & (d >= 70), 'KDJD_signal'] = 1
    table.loc[(d.shift(1) > 30) & (d <= 30), 'KDJD_signal'] = -1
    return table

# -------------------------- VMA指标 --------------------------
def VMA_signal(table, N=20):
    vma = VMA(table['close'], table['high'], table['low'], table['open'], N)
    table['VMA_signal'] = 0
    vma = pd.Series(vma, index=table.index)
    # 价格上穿VMA买入，下穿卖出
    table.loc[(table['close'].shift(1) < vma.shift(1)) &
             (table['close'] > vma), 'VMA_signal'] = 1
    table.loc[(table['close'].shift(1) > vma.shift(1)) &
             (table['close'] < vma), 'VMA_signal'] = -1
    return table

# -------------------------- BIAS指标 --------------------------
def BIAS_signal(table, N=6):
    bias = BIAS(table['close'], N)
    table['BIAS_signal'] = 0
    # BIAS6>5且BIAS12>7且BIAS24>11时买入，反则卖出
    bias6 = BIAS(table['close'], 6)
    bias12 = BIAS(table['close'], 12)
    bias24 = BIAS(table['close'], 24)
    table.loc[(bias6 > 5) & (bias12 > 7) & (bias24 > 11), 'BIAS_signal'] = 1
    table.loc[(bias6 < 5) & (bias12 < 7) & (bias24 < 11), 'BIAS_signal'] = -1
    return table

# -------------------------- WMA指标 --------------------------
def WMA_signal(table, N=20):
    wma = WMA(table['close'], N)
    wma = pd.Series(wma, index=table.index)
    table['WMA_signal'] = 0
    # 收盘价上穿WMA买入，下穿卖出
    table.loc[(table['close'].shift(1) < wma.shift(1)) &
             (table['close'] > wma), 'WMA_signal'] = 1
    table.loc[(table['close'].shift(1) > wma.shift(1)) &
             (table['close'] < wma), 'WMA_signal'] = -1
    return table

# -------------------------- DDI指标 --------------------------
def DDI_signal(table, N=40):
    hl = table['high'] + table['low']
    high_abs = ABS(table['high'] - REF(table['high'], 1))
    low_abs = ABS(table['low'] - REF(table['low'], 1))

    dmz = IF(hl > REF(hl, 1), MAX(high_abs, low_abs), 0)
    dmf = IF(hl < REF(hl, 1), MAX(high_abs, low_abs), 0)

    diz = SUM(dmz, N) / (SUM(dmz, N) + SUM(dmf, N))
    dif = SUM(dmf, N) / (SUM(dmz, N) + SUM(dmf, N))
    ddi = diz - dif
    ddi = pd.Series(ddi, index=table.index)

    table['DDI_signal'] = 0
    table.loc[(ddi.shift(1) < 0) & (ddi >= 0), 'DDI_signal'] = 1
    table.loc[(ddi.shift(1) > 0) & (ddi <= 0), 'DDI_signal'] = -1
    return table


# -------------------------- HMA指标 --------------------------
def HMA_signal(table, N=20):
    hma = MA(table['high'], N)
    hma = pd.Series(hma, index=table.index)
    table['HMA_signal'] = 0
    table.loc[(table['high'].shift(1) < hma.shift(1)) &
              (table['high'] > hma), 'HMA_signal'] = 1
    table.loc[(table['high'].shift(1) > hma.shift(1)) &
              (table['high'] < hma), 'HMA_signal'] = -1
    return table


# -------------------------- SROC指标 --------------------------
def SROC_signal(table, N=13, M=21):
    emap = EMA(table['close'], N)
    sroc = (emap - REF(emap, M)) / REF(emap, M)
    sroc = pd.Series(sroc, index=table.index)
    table['SROC_signal'] = 0
    table.loc[(sroc.shift(1) < 0) & (sroc >= 0), 'SROC_signal'] = 1
    table.loc[(sroc.shift(1) > 0) & (sroc <= 0), 'SROC_signal'] = -1
    return table


# -------------------------- EXPMA指标 --------------------------
def EXPMA_signal(table, N=12):
    expma = EMA(table['close'], N)
    expma = pd.Series(expma, index=table.index)
    table['EXPMA_signal'] = 0
    table.loc[(table['close'].shift(1) < expma.shift(1)) &
              (table['close'] > expma), 'EXPMA_signal'] = 1
    table.loc[(table['close'].shift(1) > expma.shift(1)) &
              (table['close'] < expma), 'EXPMA_signal'] = -1
    return table


# -------------------------- DC指标 --------------------------
def DC_signal(table, N=20):
    upper = HHV(table['high'], N)
    lower = LLV(table['low'], N)
    middle = (upper + lower) / 2
    middle = pd.Series(middle, index=table.index)
    table['DC_signal'] = 0
    table.loc[(table['close'].shift(1) < middle.shift(1)) &
              (table['close'] > middle), 'DC_signal'] = 1
    table.loc[(table['close'].shift(1) > middle.shift(1)) &
              (table['close'] < middle), 'DC_signal'] = -1
    return table


# -------------------------- VIDYA指标 --------------------------
def VIDYA_signal(table, N=10):
    vi = ABS(table['close'] - REF(table['close'], N)) / SUM(ABS(table['close'] - REF(table['close'], 1)), N)
    vidya = vi * table['close'] + (1 - vi) * REF(table['close'], 1)
    vidya = pd.Series(vidya, index=table.index)
    table['VIDYA_signal'] = 0
    table.loc[(table['close'].shift(1) < vidya.shift(1)) &
              (table['close'] > vidya), 'VIDYA_signal'] = 1
    table.loc[(table['close'].shift(1) > vidya.shift(1)) &
              (table['close'] < vidya), 'VIDYA_signal'] = -1
    return table


# -------------------------- Ostick指标 --------------------------
def Ostick_signal(table, N=20):
    ostick = MA(table['close'] - table['open'], N)
    ostick = pd.Series(ostick, index=table.index)
    table['Ostick_signal'] = 0
    table.loc[(ostick.shift(1) < 0) & (ostick >= 0), 'Ostick_signal'] = 1
    table.loc[(ostick.shift(1) > 0) & (ostick <= 0), 'Ostick_signal'] = -1
    return table


# -------------------------- FB指标 --------------------------
def FB_signal(table, N=20, param=1.618):
    tr = MAX(table['high'] - table['low'],
             MAX(ABS(table['high'] - REF(table['close'], 1)),
                 ABS(table['low'] - REF(table['close'], 1))))
    atr = MA(tr, N)
    middle = MA(table['close'], N)
    upper1 = middle + param * atr
    upper2 = middle + 2.618 * atr
    lower1 = middle - param * atr
    lower2 = middle - 2.618 * atr
    upper1 = pd.Series(upper1, index=table.index)
    upper2 = pd.Series(upper2, index=table.index)
    lower1 = pd.Series(lower1, index=table.index)
    lower2 = pd.Series(lower2, index=table.index)

    table['FB_signal'] = 0
    # 突破上轨（较高两个）
    table.loc[table['close'] > upper2, 'FB_signal'] = 1
    table.loc[table['close'] > upper1, 'FB_signal'] = 1
    # 突破下轨（较低两个）
    table.loc[table['close'] < lower2, 'FB_signal'] = -1
    table.loc[table['close'] < lower1, 'FB_signal'] = -1
    return table


# -------------------------- DEMA指标 --------------------------
def DEMA_signal(table, N=60):
    ema = EMA(table['close'], N)
    dema = 2 * ema - EMA(ema, N)
    dema = pd.Series(dema, index=table.index)
    table['DEMA_signal'] = 0
    table.loc[(table['close'].shift(1) < dema.shift(1)) &
              (table['close'] > dema), 'DEMA_signal'] = 1
    table.loc[(table['close'].shift(1) > dema.shift(1)) &
              (table['close'] < dema), 'DEMA_signal'] = -1
    return table


# -------------------------- APZ指标 --------------------------
def APZ_signal(table, N=10, M=20, param=2):
    vol = EMA(EMA(table['high'] - table['low'], N), N)
    emaclose = EMA(EMA(table['close'], M), M)
    upper = emaclose + param * vol
    lower = emaclose - param * vol
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)

    table['APZ_signal'] = 0
    table.loc[table['close'] > upper, 'APZ_signal'] = 1
    table.loc[table['close'] < lower, 'APZ_signal'] = -1
    return table

# -------------------------- ASI指标 --------------------------
def ASI_signal(table, N=20, M=20):
    # 计算ASI指标
    a = ABS(table['high'] - REF(table['close'], 1))
    b = ABS(table['low'] - REF(table['close'], 1))
    c = ABS(table['high'] - REF(table['low'], 1))
    d = ABS(REF(table['close'], 1) - REF(table['open'], 1))

    k = MAX(a, b)
    r1 = a + 0.5 * b + 0.25 * d
    r2 = b + 0.5 * a + 0.25 * d
    r3 = c + 0.25 * d

    r = np.where((c >= a) & (c >= b), r3, np.where(a >= b, r1, r2))
    si = 50 * (table['close'] - REF(table['close'], 1) +
               (REF(table['close'], 1) - REF(table['open'], 1)) +
               0.5 * (table['close'] - table['open'])) / r * k / MAX(table['high'] - table['low'], N)

    asi = CUM_SUM(si)
    asima = MA(asi, M)
    asi = pd.Series(asi, index=table.index)
    asima = pd.Series(asima, index=table.index)

    # 信号规则：ASI上穿ASIMA买入，下穿卖出
    table['ASI_signal'] = 0
    table.loc[(asi.shift(1) < asima.shift(1)) & (asi > asima), 'ASI_signal'] = 1
    table.loc[(asi.shift(1) > asima.shift(1)) & (asi < asima), 'ASI_signal'] = -1
    return table


# -------------------------- Arron指标 --------------------------
def Arron_signal(table, N=20):
    # 计算最高价最低价出现位置
    high_len = BARSLAST(table['high'] == HHV(table['high'], N))
    low_len = BARSLAST(table['low'] == LLV(table['low'], N))

    arron_up = (N - high_len) / N * 100
    arron_down = (N - low_len) / N * 100
    arron_os = arron_up - arron_down
    arron_os = pd.Series(arron_os, index=table.index)

    # 信号规则：ArronOs上穿20买入，下穿-20卖出
    table['Arron_signal'] = 0
    table.loc[(arron_os.shift(1) < 20) & (arron_os >= 20), 'Arron_signal'] = 1
    table.loc[(arron_os.shift(1) > -20) & (arron_os <= -20), 'Arron_signal'] = -1
    return table


# -------------------------- KC指标 --------------------------
def KC_signal(table, N=14, M=20):
    # 计算Keltner通道
    tr = MAX(ABS(table['high'] - table['low']),
             MAX(ABS(table['high'] - REF(table['close'], 1)),
                 ABS(REF(table['close'], 1) - table['low'])))
    atr = MA(tr, N)
    middle = EMA(table['close'], M)
    upper = middle + 2 * atr
    lower = middle - 2 * atr
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)

    # 信号规则：收盘价突破上轨买入，突破下轨卖出
    table['KC_signal'] = 0
    table.loc[table['close'] > upper, 'KC_signal'] = 1
    table.loc[table['close'] < lower, 'KC_signal'] = -1
    return table


# -------------------------- MTM指标 --------------------------
def MTM_signal(table, N=60):
    mtm = table['close'] - REF(table['close'], N)
    mtm = pd.Series(mtm, index=table.index)
    # 信号规则：MTM上穿0买入，下穿0卖出
    table['MTM_signal'] = 0
    table.loc[(mtm.shift(1) < 0) & (mtm >= 0), 'MTM_signal'] = 1
    table.loc[(mtm.shift(1) > 0) & (mtm <= 0), 'MTM_signal'] = -1
    return table


# -------------------------- CR指标 --------------------------
def CR_signal(table, N=20):
    typ = (table['high'] + table['low'] + table['close']) / 3
    h = MAX(table['high'] - REF(typ, 1), 0)
    l = MAX(REF(typ, 1) - table['low'], 0)
    cr = SUM(h, N) / SUM(l, N) * 100
    cr = pd.Series(cr, index=table.index)

    # 信号规则：CR上穿200买入，下穿50卖出
    table['CR_signal'] = 0
    table.loc[(cr.shift(1) < 200) & (cr >= 200), 'CR_signal'] = 1
    table.loc[(cr.shift(1) > 50) & (cr <= 50), 'CR_signal'] = -1
    return table


# -------------------------- BOP指标 --------------------------
def BOP_signal(table, N=20):
    bop = MA((table['close'] - table['open']) / (table['high'] - table['low']), N)
    bop = pd.Series(bop, index=table.index)
    # 信号规则：BOP上穿0.5买入，下穿-0.5卖出
    table['BOP_signal'] = 0
    table.loc[(bop.shift(1) < 0.5) & (bop >= 0.5), 'BOP_signal'] = 1
    table.loc[(bop.shift(1) > -0.5) & (bop <= -0.5), 'BOP_signal'] = -1
    return table


# -------------------------- HULLMA指标 --------------------------
def HULLMA_signal(table, N=20):
    ema1 = EMA(table['close'], N // 2)
    ema2 = EMA(table['close'], N)
    x = 2 * ema1 - ema2
    hullma = EMA(x, int(np.sqrt(N)))
    hullma = pd.Series(hullma, index=table.index)

    # 信号规则：收盘价上穿HULLMA买入
    table['HULLMA_signal'] = 0
    table.loc[(table['close'].shift(1) < hullma.shift(1)) &
              (table['close'] > hullma), 'HULLMA_signal'] = 1
    table.loc[(table['close'].shift(1) > hullma.shift(1)) &
              (table['close'] < hullma), 'HULLMA_signal'] = -1
    return table


# -------------------------- COPP指标 --------------------------
def COPP_signal(table, N1=10, N2=20, M=5):
    rc = 100 * ((table['close'] - REF(table['close'], N1)) / REF(table['close'], N1) +
                (table['close'] - REF(table['close'], N2)) / REF(table['close'], N2))
    copp = WMA(rc, M)
    copp = pd.Series(copp, index=table.index)

    # 信号规则：COPP上穿0买入，下穿0卖出
    table['COPP_signal'] = 0
    table.loc[(copp.shift(1) < 0) & (copp >= 0), 'COPP_signal'] = 1
    table.loc[(copp.shift(1) > 0) & (copp <= 0), 'COPP_signal'] = -1
    return table


# -------------------------- ENV指标 --------------------------
def ENV_signal(table, N=25, param=0.05):
    mac = MA(table['close'], N)
    upper = mac * (1 + param)
    lower = mac * (1 - param)
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)

    # 信号规则：收盘价突破上轨买入，突破下轨卖出
    table['ENV_signal'] = 0
    table.loc[table['close'] > upper, 'ENV_signal'] = 1
    table.loc[table['close'] < lower, 'ENV_signal'] = -1
    return table


# -------------------------- RSIH指标 --------------------------
def RSIH_signal(table, N1=40, N2=20):
    close_diff = MAX(table['close'] - REF(table['close'], 1), 0)
    rsi = SMA(close_diff, N1, 1) / SMA(ABS(table['close'] - REF(table['close'], 1)), N1, 1) * 100
    rsi_signal = EMA(rsi, N2)
    rsih = rsi - rsi_signal
    rsih = pd.Series(rsih, index=table.index)

    # 信号规则：RSIH上穿0买入，下穿0卖出
    table['RSIH_signal'] = 0
    table.loc[(rsih.shift(1) < 0) & (rsih >= 0), 'RSIH_signal'] = 1
    table.loc[(rsih.shift(1) > 0) & (rsih <= 0), 'RSIH_signal'] = -1
    return table

# -------------------------- HLMA指标 --------------------------
def HLMA_signal(table, N1=20, N2=20):
    hma = MA(table['high'], N1)  # 最高价移动平均
    lma = MA(table['low'], N2)   # 最低价移动平均
    hma = pd.Series(hma, index=table.index)
    lma = pd.Series(lma, index=table.index)
    table['HLMA_signal'] = 0
    # 收盘价上穿HMA买入，下穿LMA卖出
    table.loc[(table['close'].shift(1) < hma.shift(1)) &
             (table['close'] > hma), 'HLMA_signal'] = 1
    table.loc[(table['close'].shift(1) > lma.shift(1)) &
             (table['close'] < lma), 'HLMA_signal'] = -1
    return table

# -------------------------- TSI指标 --------------------------
def TSI_signal(table, N1=25, N2=13):
    price_diff = table['close'] - REF(table['close'], 1)
    abs_diff = ABS(price_diff)
    # 双重EMA平滑
    numerator = EMA(EMA(price_diff, N1), N2)
    denominator = EMA(EMA(abs_diff, N1), N2)
    tsi = 100 * numerator / denominator
    tsi = pd.Series(tsi, index=table.index)
    # 信号规则：TSI上穿10买入，下穿-10卖出
    table['TSI_signal'] = 0
    table.loc[(tsi.shift(1) < 10) & (tsi >= 10), 'TSI_signal'] = 1
    table.loc[(tsi.shift(1) > -10) & (tsi <= -10), 'TSI_signal'] = -1
    return table

# -------------------------- BIAS36指标 --------------------------
def BIAS36_signal(table, N=6):
    bias3 = BIAS(table['close'], 3)
    bias6 = BIAS(table['close'], 6)
    mabias = MA(bias3 - bias6, N)
    bias3 = pd.Series(bias3, index=table.index)
    bias6 = pd.Series(bias6, index=table.index)
    mabias = pd.Series(mabias, index=table.index)
    # 信号规则：乖离率差上穿其均线买入
    table['BIAS36_signal'] = 0
    table.loc[((bias3 - bias6).shift(1) < mabias.shift(1)) & (bias3 - bias6 > mabias), 'BIAS36_signal'] = 1
    table.loc[((bias3 - bias6).shift(1) > mabias.shift(1)) & (bias3 - bias6 < mabias), 'BIAS36_signal'] = -1
    return table

# -------------------------- UOS指标 --------------------------
def UOS_signal(table, N1=7, N2=14, N3=28):
    trh = MAX(table['high'], REF(table['close'], 1))
    trl = MIN(table['low'], REF(table['close'], 1))
    tr = trh - trl
    xr = table['close'] - trl
    xrm = SUM(xr, N1) / SUM(tr, N1)
    xrn = SUM(xr, N2) / SUM(tr, N2)
    xro = SUM(xr, N3) / SUM(tr, N3)
    uos = 100 * (xrm*N2*N3 + xrn*N1*N3 + xro*N1*N2) / (N1*N2 + N1*N3 + N2*N3)
    uos = pd.Series(uos, index=table.index)
    # 信号规则：UOS上穿30买入，下穿70卖出
    table['UOS_signal'] = 0
    table.loc[(uos.shift(1) < 30) & (uos >= 30), 'UOS_signal'] = 1
    table.loc[(uos.shift(1) > 70) & (uos <= 70), 'UOS_signal'] = -1
    return table

# -------------------------- DZRSI指标 --------------------------
def DZRSI_signal(table, N=14, M=3, param=2):
    rsi = RSI(table['close'], N)
    rsi_middle = MA(rsi, M)
    rsi_std = STD(rsi, M)
    upper = rsi_middle + param * rsi_std
    lower = rsi_middle - param * rsi_std
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)
    # 信号规则：RSI突破上轨买入，突破下轨卖出
    table['DZRSI_signal'] = 0
    table.loc[rsi > upper, 'DZRSI_signal'] = 1
    table.loc[rsi < lower, 'DZRSI_signal'] = -1
    return table

# -------------------------- DZCCI指标 --------------------------
def DZCCI_signal(table, N=40, M=3, param=2):
    cci = CCI(table['close'], table['high'], table['low'], N)
    cci_middle = MA(cci, M)
    cci_std = STD(cci, M)
    upper = cci_middle + param * cci_std
    lower = cci_middle - param * cci_std
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)
    # 信号规则：CCI突破上轨买入，突破下轨卖出
    table['DZCCI_signal'] = 0
    table.loc[cci > upper, 'DZCCI_signal'] = 1
    table.loc[cci < lower, 'DZCCI_signal'] = -1
    return table

# -------------------------- CMF指标 --------------------------
def CMF_signal(table, N=20):
    clv = (2*table['close'] - table['low'] - table['high']) / (table['high'] - table['low'])
    cmf = SUM(clv * table['volume'], N) / SUM(table['volume'], N)
    cmf = pd.Series(cmf, index=table.index)
    # 信号规则：CMF上穿0买入，下穿0卖出
    table['CMF_signal'] = 0
    table.loc[(cmf.shift(1) < 0) & (cmf >= 0), 'CMF_signal'] = 1
    table.loc[(cmf.shift(1) > 0) & (cmf <= 0), 'CMF_signal'] = -1
    return table

# -------------------------- PPO指标 --------------------------
def PPO_signal(table, N1=12, N2=26, N3=9):
    ema1 = EMA(table['close'], N1)
    ema2 = EMA(table['close'], N2)
    ppo = (ema1 - ema2) / ema2
    signal = EMA(ppo, N3)
    ppo = pd.Series(ppo, index=table.index)
    signal = pd.Series(signal, index=table.index)
    # 信号规则：PPO上穿信号线买入
    table['PPO_signal'] = 0
    table.loc[(ppo.shift(1) < signal.shift(1)) & (ppo > signal), 'PPO_signal'] = 1
    table.loc[(ppo.shift(1) > signal.shift(1)) & (ppo < signal), 'PPO_signal'] = -1
    return table

# -------------------------- RWI指标 --------------------------
def RWI_signal(table, N=14):
    tr = MAX(ABS(table['high'] - table['low']),
            MAX(ABS(table['high'] - REF(table['close'], 1)),
                ABS(REF(table['close'], 1) - table['low'])))
    atr = MA(tr, N)
    rwih = (table['high'] - REF(table['low'], 1)) / (atr * np.sqrt(N))
    rwil = (REF(table['high'], 1) - table['low']) / (atr * np.sqrt(N))
    rwih = pd.Series(rwih, index=table.index)
    rwil = pd.Series(rwil, index=table.index)
    # 信号规则：RWIH>1买入，RWIL>1卖出
    table['RWI_signal'] = 0
    table.loc[rwih > 1, 'RWI_signal'] = 1
    table.loc[rwil > 1, 'RWI_signal'] = -1
    return table

# -------------------------- ATR指标 --------------------------
def ATR_signal(table, N=14):
    tr = MAX(ABS(table['high'] - table['low']),
            MAX(ABS(table['high'] - REF(table['close'], 1)),
                ABS(REF(table['close'], 1) - table['low'])))
    atr = MA(tr, N)
    upper = LLV(table['low'], N//2) + 3 * atr
    lower = HHV(table['high'], N//2) - 3 * atr
    upper = pd.Series(upper, index=table.index)
    lower = pd.Series(lower, index=table.index)
    # 信号规则：收盘价突破通道买入/卖出
    table['ATR_signal'] = 0
    table.loc[table['close'] > upper, 'ATR_signal'] = 1
    table.loc[table['close'] < lower, 'ATR_signal'] = -1
    return table


# ======================= 表34：价格动量指标（续） =======================
# -------------------------- WAD指标 --------------------------
def WAD_signal(table, N=20):
    trh = MAX(table['high'], REF(table['close'], 1))
    trl = MIN(table['low'], REF(table['close'], 1))
    ad = IF(table['close'] > REF(table['close'], 1),
            table['close'] - trl,
            IF(table['close'] < REF(table['close'], 1),
               table['close'] - trh, 0))
    wad = CUM_SUM(ad)
    wad_ma = MA(wad, N)
    wad = pd.Series(wad, index=table.index)
    wad_ma = pd.Series(wad_ma, index=table.index)

    # 信号规则：WAD上穿其均线买入
    table['WAD_signal'] = 0
    table.loc[(wad.shift(1) < wad_ma.shift(1)) & (wad > wad_ma), 'WAD_signal'] = 1
    table.loc[(wad.shift(1) > wad_ma.shift(1)) & (wad < wad_ma), 'WAD_signal'] = -1
    return table


# -------------------------- KST指标 --------------------------
def KST_signal(table, N1=10, N2=15, N3=20, N4=30, M=9):
    roc1 = (table['close'] - REF(table['close'], 10)) / REF(table['close'], 10)
    roc2 = (table['close'] - REF(table['close'], 15)) / REF(table['close'], 15)
    roc3 = (table['close'] - REF(table['close'], 20)) / REF(table['close'], 20)
    roc4 = (table['close'] - REF(table['close'], 30)) / REF(table['close'], 30)
    kst = MA(roc1 + 2 * roc2 + 3 * roc3 + 4 * roc4, M)
    kst = pd.Series(kst, index=table.index)

    # 信号规则：KST上穿0买入
    table['KST_signal'] = 0
    table.loc[(kst.shift(1) < 0) & (kst >= 0), 'KST_signal'] = 1
    table.loc[(kst.shift(1) > 0) & (kst <= 0), 'KST_signal'] = -1
    return table


# -------------------------- VI指标 --------------------------
def VI_signal(table, N=40):
    vmp = ABS(table['high'] - REF(table['low'], 1))
    vmn = ABS(table['low'] - REF(table['high'], 1))
    tr = MAX(ABS(table['high'] - table['low']),
             MAX(ABS(table['high'] - REF(table['close'], 1)),
                 ABS(REF(table['close'], 1) - table['low'])))
    vi_p = SUM(vmp, N) / SUM(tr, N)
    vi_n = SUM(vmn, N) / SUM(tr, N)
    vi_p = pd.Series(vi_p, index=table.index)
    vi_n = pd.Series(vi_n, index=table.index)

    # 信号规则：VI+上穿VI-买入
    table['VI_signal'] = 0
    table.loc[(vi_p.shift(1) < vi_n.shift(1)) & (vi_p > vi_n), 'VI_signal'] = 1
    table.loc[(vi_p.shift(1) > vi_n.shift(1)) & (vi_p < vi_n), 'VI_signal'] = -1
    return table


# -------------------------- DMA指标 --------------------------
def DMA_signal(table, N1=10, N2=50, M=10):
    dma = MA(table['close'], N1) - MA(table['close'], N2)
    ama = MA(dma, M)
    dma = pd.Series(dma, index=table.index)
    ama = pd.Series(ama, index=table.index)

    # 信号规则：DMA上穿AMA买入
    table['DMA_signal'] = 0
    table.loc[(dma.shift(1) < ama.shift(1)) & (dma > ama), 'DMA_signal'] = 1
    table.loc[(dma.shift(1) > ama.shift(1)) & (dma < ama), 'DMA_signal'] = -1
    return table


# -------------------------- MICD指标 --------------------------
def MICD_signal(table, N=20, N1=10, N2=20, M=10):
    mi = table['close'] - REF(table['close'], 1)
    mtmma = SMA(mi, N, 1)
    dif = MA(REF(mtmma, 1), N1) - MA(REF(mtmma, 1), N2)
    micd = SMA(dif, M, 1)
    micd = pd.Series(micd, index=table.index)

    # 信号规则：MICD上穿0买入
    table['MICD_signal'] = 0
    table.loc[(micd.shift(1) < 0) & (micd >= 0), 'MICD_signal'] = 1
    table.loc[(micd.shift(1) > 0) & (micd <= 0), 'MICD_signal'] = -1
    return table


# -------------------------- PMO指标 --------------------------
def PMO_signal(table, N1=10, N2=40, N3=20):
    roc = (table['close'] - REF(table['close'], 1)) / REF(table['close'], 1)
    roc_ma = DMA(roc, 2 / N1)
    pmo = DMA(roc_ma * 10, 2 / N2)
    signal = DMA(pmo, 2 / (N3 + 1))
    pmo = pd.Series(pmo, index=table.index)
    signal = pd.Series(signal, index=table.index)

    # 信号规则：PMO上穿信号线买入
    table['PMO_signal'] = 0
    table.loc[(pmo.shift(1) < signal.shift(1)) & (pmo > signal), 'PMO_signal'] = 1
    table.loc[(pmo.shift(1) > signal.shift(1)) & (pmo < signal), 'PMO_signal'] = -1
    return table


# -------------------------- RCCD指标 --------------------------
def RCCD_signal(table, N=40, N1=20, N2=40, M=40):
    rc = table['close'] / REF(table['close'], N)
    arc1 = SMA(REF(rc, 1), M, 1)
    dif = MA(REF(arc1, 1), N1) - MA(REF(arc1, 1), N2)
    rccd = SMA(dif, M, 1)
    rccd = pd.Series(rccd, index=table.index)

    # 信号规则：RCCD上穿0买入
    table['RCCD_signal'] = 0
    table.loc[(rccd.shift(1) < 0) & (rccd >= 0), 'RCCD_signal'] = 1
    table.loc[(rccd.shift(1) > 0) & (rccd <= 0), 'RCCD_signal'] = -1
    return table


# -------------------------- KAMA指标 --------------------------
def KAMA_signal(table, N=10, N1=2, N2=30):
    direction = table['close'] - REF(table['close'], N)
    volatility = SUM(ABS(table['close'] - REF(table['close'], 1)), N)
    er = ABS(direction) / volatility
    fast = 2 / (N1 + 1)
    slow = 2 / (N2 + 1)
    sc = (er * (fast - slow) + slow) ** 2
    sc = pd.Series(sc, index=table.index)

    # 迭代计算KAMA
    kama = [table['close'].iloc[0]]
    for i in range(1, len(table)):
        kama.append(sc.iloc[i] * table['close'].iloc[i] + (1 - sc.iloc[i]) * kama[-1])
    table['KAMA'] = kama

    # 信号规则：价格上穿KAMA买入
    table['KAMA_signal'] = 0
    table.loc[(table['close'].shift(1) < table['KAMA'].shift(1)) &
              (table['close'] > table['KAMA']), 'KAMA_signal'] = 1
    table.loc[(table['close'].shift(1) > table['KAMA'].shift(1)) &
              (table['close'] < table['KAMA']), 'KAMA_signal'] = -1
    return table


# -------------------------- AWS指标 --------------------------
def AWS_signal(table, N=20):
    aws = EMA(EMA(EMA(table['close'], N), N), N)
    aws = pd.Series(aws, index=table.index)
    # 信号规则：价格上穿AWS买入
    table['AWS_signal'] = 0
    table.loc[(table['close'].shift(1) < aws.shift(1)) &
              (table['close'] > aws), 'AWS_signal'] = 1
    table.loc[(table['close'].shift(1) > aws.shift(1)) &
              (table['close'] < aws), 'AWS_signal'] = -1
    return table


# -------------------------- ARBR指标 --------------------------
def ARBR_signal(table, N=26):
    ar = SUM(table['high'] - table['open'], N) / SUM(table['open'] - table['low'], N) * 100
    br = SUM(table['high'] - REF(table['close'], 1), N) / SUM(REF(table['close'], 1) - table['low'], N) * 100
    ar = pd.Series(ar, index=table.index)
    br = pd.Series(br, index=table.index)

    # 信号规则：AR上穿50买入，BR下穿50卖出
    table['ARBR_signal'] = 0
    table.loc[(ar.shift(1) < 50) & (ar >= 50), 'ARBR_signal'] = 1
    table.loc[(br.shift(1) > 50) & (br <= 50), 'ARBR_signal'] = -1
    return table


# -------------------------- ADXR指标 --------------------------
def ADXR_signal(table, N=6):
    # 计算ADX指标
    PDI, MDI, ADX, ADXR_prev = DMI(table['close'], table['high'], table['low'], M1=14, M2=6)
    # 计算ADXR指标
    ADXR = (ADX + REF(ADX, N)) / 2
    ADXR = pd.Series(ADXR, index=table.index)
    ADX = pd.Series(ADX, index=table.index)

    # 信号规则：ADX上穿ADXR买入，下穿ADXR卖出
    table['ADXR_signal'] = 0
    table.loc[(ADX.shift(1) < ADXR.shift(1)) & (ADX >= ADXR), 'ADXR_signal'] = 1
    table.loc[(ADX.shift(1) > ADXR.shift(1)) & (ADX <= ADXR), 'ADXR_signal'] = -1
    return table


# -------------------------- SMI指标 --------------------------
def SMI_signal(table, N1=20, N2=20, N3=20):
    M = (HHV(table['high'], N1) + LLV(table['low'], N1)) / 2
    D = table['close'] - M
    DS = EMA(EMA(D, N2), N2)
    DHL = EMA(EMA(HHV(table['high'], N1) - LLV(table['low'], N1), N2), N2)
    SMI = 100 * DS / DHL
    SMIMA = MA(SMI, N3)
    SMI = pd.Series(SMI, index=table.index)
    SMIMA = pd.Series(SMIMA, index=table.index)

    # 信号规则：SMI上穿SMIMA买入，下穿SMIMA卖出
    table['SMI_signal'] = 0
    table.loc[(SMI.shift(1) < SMIMA.shift(1)) & (SMI >= SMIMA), 'SMI_signal'] = 1
    table.loc[(SMI.shift(1) > SMIMA.shift(1)) & (SMI <= SMIMA), 'SMI_signal'] = -1
    return table


# -------------------------- SI指标 --------------------------
def SI_signal(table, N=20, M=20):
    A = ABS(table['high'] - REF(table['close'], 1))
    B = ABS(table['low'] - REF(table['close'], 1))
    C = ABS(table['high'] - REF(table['low'], 1))
    D = ABS(REF(table['close'], 1) - REF(table['open'], 1))
    K = MAX(A, B)
    R = IF((C >= A) & (C >= B), C + 0.25 * D, IF(A >= B, A + 0.5 * B + 0.25 * D, B + 0.5 * A + 0.25 * D))
    SI = 50 * (table['close'] - REF(table['close'], 1) + (REF(table['close'], 1) - REF(table['open'], 1)) + 0.5 * (
                table['close'] - table['open'])) / R * K / MAX(table['high'] - table['low'], N)
    ASI = CUM_SUM(SI)
    ASIMA = MA(ASI, M)
    ASI = pd.Series(ASI, index=table.index)
    ASIMA = pd.Series(ASIMA, index=table.index)

    # 信号规则：ASI上穿ASIMA买入，下穿ASIMA卖出
    table['SI_signal'] = 0
    table.loc[(ASI.shift(1) < ASIMA.shift(1)) & (ASI >= ASIMA), 'SI_signal'] = 1
    table.loc[(ASI.shift(1) > ASIMA.shift(1)) & (ASI <= ASIMA), 'SI_signal'] = -1
    return table


# -------------------------- DO指标 --------------------------
def DO_signal(table, N=20):
    RSI_val = RSI(table['close'], N=14)
    DO = EMA(EMA(RSI_val, N), N)
    DO = pd.Series(DO, index=table.index)

    # 信号规则：DO上穿0线买入，下穿0线卖出（示例逻辑，需按实际文档调整）
    table['DO_signal'] = 0
    table.loc[(DO.shift(1) < 0) & (DO >= 0), 'DO_signal'] = 1
    table.loc[(DO.shift(1) > 0) & (DO <= 0), 'DO_signal'] = -1
    return table


# -------------------------- DBCD指标 --------------------------
def DBCD_signal(table, N=5, M=16, T=17):
    BIAS = (table['close'] - MA(table['close'], N)) / MA(table['close'], N) * 100
    BIAS_DIF = BIAS - REF(BIAS, M)
    DBCD = SMA(BIAS_DIF, T, 1)
    DBCD = pd.Series(DBCD, index=table.index)

    # 信号规则：DBCD上穿5%买入，下穿-5%卖出
    table['DBCD_signal'] = 0
    table.loc[(DBCD.shift(1) < 5) & (DBCD >= 5), 'DBCD_signal'] = 1
    table.loc[(DBCD.shift(1) > -5) & (DBCD <= -5), 'DBCD_signal'] = -1
    return table


# -------------------------- DZRSI指标 --------------------------
def DZRSI_1_signal(table, N=14, M=3, PARAM=2):
    RSI_val = RSI(table['close'], N)
    RSI_MIDDLE = MA(RSI_val, M)
    RSI_UPPER = RSI_MIDDLE + PARAM * STD(RSI_val, M)
    RSI_LOWER = RSI_MIDDLE - PARAM * STD(RSI_val, M)
    RSI_UPPER = pd.Series(RSI_UPPER, index=table.index)
    RSI_LOWER = pd.Series(RSI_LOWER, index=table.index)
    RSI_val = pd.Series(RSI_val, index=table.index)

    # 信号规则：RSI上穿上轨买入，下穿下轨卖出
    table['DZRSI_1_signal'] = 0
    table.loc[(RSI_val.shift(1) < RSI_UPPER.shift(1)) & (RSI_val >= RSI_UPPER), 'DZRSI_1_signal'] = 1
    table.loc[(RSI_val.shift(1) > RSI_LOWER.shift(1)) & (RSI_val <= RSI_LOWER), 'DZRSI_1_signal'] = -1
    return table


# -------------------------- CV指标 --------------------------
def CV_signal(table, N=10):
    H_L_EMA = EMA(table['high'] - table['low'], N)
    CV = (H_L_EMA - REF(H_L_EMA, N)) / REF(H_L_EMA, N) * 100
    CV = pd.Series(CV, index=table.index)

    # 信号规则：CV绝对值下穿30买入，上穿70卖出
    table['CV_signal'] = 0
    table.loc[(ABS(CV.shift(1)) >= 30) & (ABS(CV) < 30), 'CV_signal'] = 1
    table.loc[(ABS(CV.shift(1)) <= 70) & (ABS(CV) > 70), 'CV_signal'] = -1
    return table


# -------------------------- KDJ指标 --------------------------
def KDJ_signal(table, N=40):
    low_n = LLV(table['low'], N)
    high_n = HHV(table['high'], N)
    rsv = (table['close'] - low_n) / (high_n - low_n) * 100
    k = SMA(rsv, 3, 1)
    d = SMA(k, 3, 1)
    k = pd.Series(k, index=table.index)
    d = pd.Series(d, index=table.index)

    # 信号规则：D<20且K上穿D买入，D>80且K下穿D卖出
    table['KDJ_signal'] = 0
    buy_cond = (d < 20) & (k.shift(1) < d.shift(1)) & (k >= d)
    sell_cond = (d > 80) & (k.shift(1) > d.shift(1)) & (k <= d)
    table.loc[buy_cond, 'KDJ_signal'] = 1
    table.loc[sell_cond, 'KDJ_signal'] = -1
    return table


# -------------------------- RMI指标 --------------------------
def RMI_signal(table, N=7):
    close_diff = table['close'] - REF(table['close'], 4)
    close_up = IF(close_diff > 0, close_diff, 0)
    close_down = IF(close_diff < 0, -close_diff, 0)
    sum_up = SMA(close_up, N, 1)
    sum_down = SMA(close_down, N, 1)
    rmi = 100 * sum_up / (sum_up + sum_down)
    rmi = pd.Series(rmi, index=table.index)

    # 信号规则：RMI上穿70买入，下穿30卖出
    table['RMI_signal'] = 0
    table.loc[(rmi.shift(1) < 70) & (rmi >= 70), 'RMI_signal'] = 1
    table.loc[(rmi.shift(1) > 30) & (rmi <= 30), 'RMI_signal'] = -1
    return table


# -------------------------- SKDJ指标 --------------------------
def SKDJ_signal(table, N=60, M=5):
    low_n = LLV(table['low'], N)
    high_n = HHV(table['high'], N)
    rsv = (table['close'] - low_n) / (high_n - low_n) * 100
    k = SMA(SMA(rsv, 3, 1), 3, 1)
    d = MA(k, 3)
    k = pd.Series(k, index=table.index)
    d = pd.Series(d, index=table.index)

    # 信号规则：D<40且K上穿D买入，D>60且K下穿D卖出
    table['SKDJ_signal'] = 0
    buy_cond = (d < 40) & (k.shift(1) < d.shift(1)) & (k >= d)
    sell_cond = (d > 60) & (k.shift(1) > d.shift(1)) & (k <= d)
    table.loc[buy_cond, 'SKDJ_signal'] = 1
    table.loc[sell_cond, 'SKDJ_signal'] = -1
    return table


# -------------------------- CCI指标 --------------------------
def CCI_signal(table, N=14):
    tp = (table['high'] + table['low'] + table['close']) / 3
    ma_tp = MA(tp, N)
    md = MA(ABS(tp - ma_tp), N)
    cci = (tp - ma_tp) / (0.015 * md)
    cci = pd.Series(cci, index=table.index)

    # 信号规则：CCI下穿-100买入，上穿100卖出
    table['CCI_signal'] = 0
    table.loc[(cci.shift(1) > -100) & (cci <= -100), 'CCI_signal'] = 1
    table.loc[(cci.shift(1) < 100) & (cci >= 100), 'CCI_signal'] = -1
    return table


# -------------------------- RSI指标 --------------------------
def RSI_signal(table, N=24):
    delta = table['close'] - REF(table['close'], 1)
    up = IF(delta > 0, delta, 0)
    down = IF(delta < 0, -delta, 0)
    rs = SMA(up, N, 1) / SMA(down, N, 1)
    rsi = 100 * rs / (1 + rs)
    rsi = pd.Series(rsi, index=table.index)

    # 信号规则：RSI上穿40买入，下穿60卖出
    table['RSI_signal'] = 0
    table.loc[(rsi.shift(1) < 40) & (rsi >= 40), 'RSI_signal'] = 1
    table.loc[(rsi.shift(1) > 60) & (rsi <= 60), 'RSI_signal'] = -1
    return table


# -------------------------- ROC指标 --------------------------
def ROC_signal(table, N=100):
    roc = (table['close'] - REF(table['close'], N)) / REF(table['close'], N) * 100
    roc = pd.Series(roc, index=table.index)

    # 信号规则：ROC上穿5%买入，下穿-5%卖出
    table['ROC_signal'] = 0
    table.loc[(roc.shift(1) < 5) & (roc >= 5), 'ROC_signal'] = 1
    table.loc[(roc.shift(1) > -5) & (roc <= -5), 'ROC_signal'] = -1
    return table


# -------------------------- WR指标 --------------------------
def WR_signal(table, N=10):
    high_n = HHV(table['high'], N)
    low_n = LLV(table['low'], N)
    wr = 100 * (high_n - table['close']) / (high_n - low_n)
    wr = pd.Series(wr, index=table.index)

    # 信号规则：WR上穿80买入，下穿20卖出
    table['WR_signal'] = 0
    table.loc[(wr.shift(1) < 80) & (wr >= 80), 'WR_signal'] = 1
    table.loc[(wr.shift(1) > 20) & (wr <= 20), 'WR_signal'] = -1
    return table


# -------------------------- STC指标 --------------------------
def STC_signal(table, N1=23, N2=50, N=40):
    macd = EMA(table['close'], N1) - EMA(table['close'], N2)
    v1 = LLV(macd, N)
    v2 = HHV(macd, N) - v1
    fk = np.full_like(macd, np.nan)  # 初始化FK为全NaN数组
    fk = IF(v2 > 0, (macd - v1) / v2 * 100, REF(fk, 1))
    fd = SMA(fk, N, 1)
    v3 = LLV(fd, N)
    v4 = HHV(fd, N) - v3
    sk = np.full_like(macd, np.nan)  # 初始化FK为全NaN数组
    sk = IF(v4 > 0, (fd - v3) / v4 * 100, REF(sk, 1))
    stc = SMA(sk, N, 1)
    stc = pd.Series(stc, index=table.index)

    # 信号规则：STC上穿25买入，下穿75卖出
    table['STC_signal'] = 0
    table.loc[(stc.shift(1) < 25) & (stc >= 25), 'STC_signal'] = 1
    table.loc[(stc.shift(1) > 75) & (stc <= 75), 'STC_signal'] = -1
    return table


# -------------------------- RVI指标 --------------------------
def RVI_signal(table, N1=10, N2=20):
    std_close = STD(table['close'], N1)
    ustd = SMA(IF(table['close'] > REF(table['close'], 1), std_close, 0), N2, 1)
    dstd = SMA(IF(table['close'] < REF(table['close'], 1), std_close, 0), N2, 1)
    rvi = 100 * ustd / (ustd + dstd)
    rvi = pd.Series(rvi, index=table.index)

    # 信号规则：RVI上穿30买入，下穿70卖出
    table['RVI_signal'] = 0
    table.loc[(rvi.shift(1) < 30) & (rvi >= 30), 'RVI_signal'] = 1
    table.loc[(rvi.shift(1) > 70) & (rvi <= 70), 'RVI_signal'] = -1
    return table


# -------------------------- RSIS指标 --------------------------
def RSIS_signal(table, N=120, M=20):
    delta = table['close'] - REF(table['close'], 1)
    up = IF(delta > 0, delta, 0)
    down = IF(delta < 0, -delta, 0)
    rs = SMA(up, N, 1) / SMA(down, N, 1)
    rsi = 100 * rs / (1 + rs)
    rsis = (rsi - LLV(rsi, N)) / (HHV(rsi, N) - LLV(rsi, N)) * 100
    rsisma = EMA(rsis, M)
    rsisma = pd.Series(rsisma, index=table.index)

    # 信号规则：RSISMA上穿40买入，下穿60卖出
    table['RSIS_signal'] = 0
    table.loc[(rsisma.shift(1) < 40) & (rsisma >= 40), 'RSIS_signal'] = 1
    table.loc[(rsisma.shift(1) > 60) & (rsisma <= 60), 'RSIS_signal'] = -1
    return table


# -------------------------- MAAMT指标 --------------------------
def MAAMT_signal(table, N=40):
    maamt = MA(table['amount'], N)
    maamt = pd.Series(maamt, index=table.index)

    # 信号规则：成交额上穿MAAMT买入，下穿MAAMT卖出
    table['MAAMT_signal'] = 0
    table.loc[(table['amount'].shift(1) < maamt.shift(1)) & (table['amount'] >= maamt), 'MAAMT_signal'] = 1
    table.loc[(table['amount'].shift(1) > maamt.shift(1)) & (table['amount'] <= maamt), 'MAAMT_signal'] = -1
    return table


# -------------------------- SROCVOL指标 --------------------------
def SROCVOL_signal(table, N=20, M=10):
    emap = EMA(table['volume'], N)
    srocvol = (emap - REF(emap, M)) / REF(emap, M)
    srocvol = pd.Series(srocvol, index=table.index)

    # 信号规则：SROCVOL上穿0买入，下穿0卖出
    table['SROCVOL_signal'] = 0
    table.loc[(srocvol.shift(1) < 0) & (srocvol >= 0), 'SROCVOL_signal'] = 1
    table.loc[(srocvol.shift(1) > 0) & (srocvol <= 0), 'SROCVOL_signal'] = -1
    return table


# -------------------------- PVO指标 --------------------------
def PVO_signal(table, N1=12, N2=26):
    ema1 = EMA(table['volume'], N1)
    ema2 = EMA(table['volume'], N2)
    pvo = (ema1 - ema2) / ema2
    pvo = pd.Series(pvo, index=table.index)

    # 信号规则：PVO上穿0买入，下穿0卖出
    table['PVO_signal'] = 0
    table.loc[(pvo.shift(1) < 0) & (pvo >= 0), 'PVO_signal'] = 1
    table.loc[(pvo.shift(1) > 0) & (pvo <= 0), 'PVO_signal'] = -1
    return table


# -------------------------- BIASVOL指标 --------------------------
def BIASVOL_signal(table, N=6):
    mavol = MA(table['volume'], N)
    biasvol = (table['volume'] - mavol) / mavol * 100
    biasvol = pd.Series(biasvol, index=table.index)

    # 信号规则：BIASVOL上穿5%买入，下穿-5%卖出（简化处理单参数版本）
    table['BIASVOL_signal'] = 0
    table.loc[(biasvol.shift(1) < 5) & (biasvol >= 5), 'BIASVOL_signal'] = 1
    table.loc[(biasvol.shift(1) > -5) & (biasvol <= -5), 'BIASVOL_signal'] = -1
    return table


# -------------------------- MACDVOL指标 --------------------------
def MACDVOL_signal(table, N1=20, N2=40, N3=10):
    macdvol = EMA(table['volume'], N1) - EMA(table['volume'], N2)
    signal = MA(macdvol, N3)
    macdvol = pd.Series(macdvol, index=table.index)
    signal = pd.Series(signal, index=table.index)

    # 信号规则：MACDVOL上穿SIGNAL买入，下穿SIGNAL卖出
    table['MACDVOL_signal'] = 0
    table.loc[(macdvol.shift(1) < signal.shift(1)) & (macdvol >= signal), 'MACDVOL_signal'] = 1
    table.loc[(macdvol.shift(1) > signal.shift(1)) & (macdvol <= signal), 'MACDVOL_signal'] = -1
    return table


# -------------------------- ROCVOL指标 --------------------------
def ROCVOL_signal(table, N=80):
    rocvol = (table['volume'] - REF(table['volume'], N)) / REF(table['volume'], N)
    rocvol = pd.Series(rocvol, index=table.index)

    # 信号规则：ROCVOL上穿0买入，下穿0卖出
    table['ROCVOL_signal'] = 0
    table.loc[(rocvol.shift(1) < 0) & (rocvol >= 0), 'ROCVOL_signal'] = 1
    table.loc[(rocvol.shift(1) > 0) & (rocvol <= 0), 'ROCVOL_signal'] = -1
    return table


# -------------------------- VWAP指标 --------------------------
def VWAP_signal(table, N=20):
    typical = (table['high'] + table['low'] + table['close']) / 3
    mf = typical * table['volume']
    vwap = SUM(mf, N) / SUM(table['volume'], N)
    vwap = pd.Series(vwap, index=table.index)

    # 信号规则：价格上穿VWAP买入，下穿卖出
    table['VWAP_signal'] = 0
    table.loc[(table['close'].shift(1) < vwap.shift(1)) & (table['close'] >= vwap), 'VWAP_signal'] = 1
    table.loc[(table['close'].shift(1) > vwap.shift(1)) & (table['close'] <= vwap), 'VWAP_signal'] = -1
    return table


# -------------------------- FI指标 --------------------------
def FI_signal(table, N=13):
    fi = (table['close'] - REF(table['close'], 1)) * table['volume']
    fima = EMA(fi, N)
    fima = pd.Series(fima, index=table.index)

    # 信号规则：FIMA上穿0买入，下穿0卖出
    table['FI_signal'] = 0
    table.loc[(fima.shift(1) < 0) & (fima >= 0), 'FI_signal'] = 1
    table.loc[(fima.shift(1) > 0) & (fima <= 0), 'FI_signal'] = -1
    return table


# -------------------------- NVI指标 --------------------------
def NVI_signal(table, N=144):
    nvi_inc = IF(table['volume'] < REF(table['volume'], 1),
                 1 + (table['close'] - REF(table['close'], 1)) / REF(table['close'], 1),
                 1)
    nvi = CUM_PROD(nvi_inc)
    nvi_ma = MA(nvi, N)
    nvi = pd.Series(nvi, index=table.index)
    nvi_ma = pd.Series(nvi_ma, index=table.index)

    # 信号规则：NVI上穿其均线买入，下穿卖出
    table['NVI_signal'] = 0
    table.loc[(nvi.shift(1) < nvi_ma.shift(1)) & (nvi >= nvi_ma), 'NVI_signal'] = 1
    table.loc[(nvi.shift(1) > nvi_ma.shift(1)) & (nvi <= nvi_ma), 'NVI_signal'] = -1
    return table


# -------------------------- PVT指标 --------------------------
def PVT_signal(table, N1=13, N2=34):
    pvt = (table['close'] - REF(table['close'], 1)) / REF(table['close'], 1) * table['volume']
    pvt_ma1 = MA(pvt, N1)
    pvt_ma2 = MA(pvt, N2)
    pvt_ma1 = pd.Series(pvt_ma1, index=table.index)
    pvt_ma2 = pd.Series(pvt_ma2, index=table.index)

    # 信号规则：短期均线上穿长期均线买入
    table['PVT_signal'] = 0
    table.loc[(pvt_ma1.shift(1) < pvt_ma2.shift(1)) & (pvt_ma1 >= pvt_ma2), 'PVT_signal'] = 1
    table.loc[(pvt_ma1.shift(1) > pvt_ma2.shift(1)) & (pvt_ma1 <= pvt_ma2), 'PVT_signal'] = -1
    return table


# -------------------------- RSIV指标 --------------------------
def RSIV_signal(table, N=20):
    volup = IF(table['close'] > REF(table['close'], 1), table['volume'], 0)
    voldown = IF(table['close'] < REF(table['close'], 1), table['volume'], 0)
    sumup = SUM(volup, N)
    sumdown = SUM(voldown, N)
    rsiv = 100 * sumup / (sumup + sumdown)
    rsiv = pd.Series(rsiv, index=table.index)

    # 信号规则：RSIV上穿60买入，下穿40卖出
    table['RSIV_signal'] = 0
    table.loc[(rsiv.shift(1) < 60) & (rsiv >= 60), 'RSIV_signal'] = 1
    table.loc[(rsiv.shift(1) > 40) & (rsiv <= 40), 'RSIV_signal'] = -1
    return table


# -------------------------- AMV指标 --------------------------
def AMV_signal(table, N1=13, N2=34):
    amov = table['volume'] * (table['open'] + table['close']) / 2
    amv1 = SUM(amov, N1) / SUM(table['volume'], N1)
    amv2 = SUM(amov, N2) / SUM(table['volume'], N2)
    amv1 = pd.Series(amv1, index=table.index)
    amv2 = pd.Series(amv2, index=table.index)
    # 信号规则：短期均线上穿长期均线买入
    table['AMV_signal'] = 0
    table.loc[(amv1.shift(1) < amv2.shift(1)) & (amv1 >= amv2), 'AMV_signal'] = 1
    table.loc[(amv1.shift(1) > amv2.shift(1)) & (amv1 <= amv2), 'AMV_signal'] = -1
    return table


# -------------------------- VRAMT指标 --------------------------
def VRAMT_signal(table, N=40):
    av = IF(table['close'] > REF(table['close'], 1), table['amount'], 0)
    bv = IF(table['close'] < REF(table['close'], 1), table['amount'], 0)
    cvs = SUM(IF(table['close'] == REF(table['close'], 1), table['amount'], 0), N)
    vramt = (SUM(av, N) + cvs / 2) / (SUM(bv, N) + cvs / 2)
    # 将 vramt 转换为 pandas.Series 类型
    vramt = pd.Series(vramt, index=table.index)

    # 信号规则：VRAMT上穿180买入，下穿70卖出
    table['VRAMT_signal'] = 0
    table.loc[(vramt.shift(1) < 180) & (vramt >= 180), 'VRAMT_signal'] = 1
    table.loc[(vramt.shift(1) > 70) & (vramt <= 70), 'VRAMT_signal'] = -1
    return table


# -------------------------- WVAD指标 --------------------------
def WVAD_signal(table, N=20):
    wvad = SUM(((table['close'] - table['open']) / (table['high'] - table['low'])) * table['volume'], N)
    # 将 wvad 转换为 pandas.Series 类型
    wvad = pd.Series(wvad, index=table.index)
    # 信号规则：WVAD上穿0买入，下穿0卖出
    table['WVAD_signal'] = 0
    table.loc[(wvad.shift(1) < 0) & (wvad >= 0), 'WVAD_signal'] = 1
    table.loc[(wvad.shift(1) > 0) & (wvad <= 0), 'WVAD_signal'] = -1
    return table


# -------------------------- OBV指标 --------------------------
def OBV_signal(table, N1=10, N2=30):
    obv = CUM_SUM(IF(table['close'] > REF(table['close'], 1), table['volume'],
                     IF(table['close'] < REF(table['close'], 1), -table['volume'], 0)))
    obv_ma1 = EMA(obv, N1)
    obv_ma2 = EMA(obv, N2)
    obv_ma1 = pd.Series(obv_ma1, index=table.index)
    obv_ma2 = pd.Series(obv_ma2, index=table.index)

    # 信号规则：OBV均线金叉买入
    table['OBV_signal'] = 0
    table.loc[(obv_ma1.shift(1) < obv_ma2.shift(1)) & (obv_ma1 >= obv_ma2), 'OBV_signal'] = 1
    table.loc[(obv_ma1.shift(1) > obv_ma2.shift(1)) & (obv_ma1 <= obv_ma2), 'OBV_signal'] = -1
    return table


# -------------------------- PVI指标 --------------------------
def PVI_signal(table, N=40):
    pvi_inc = IF(table['volume'] > REF(table['volume'], 1),
                 1 + (table['close'] - REF(table['close'], 1)) / REF(table['close'], 1),
                 1)
    pvi = CUM_PROD(pvi_inc)
    pvi_ma = MA(pvi, N)
    pvi = pd.Series(pvi, index=table.index)
    pvi_ma = pd.Series(pvi_ma, index=table.index)

    # 信号规则：PVI上穿其均线买入
    table['PVI_signal'] = 0
    table.loc[(pvi.shift(1) < pvi_ma.shift(1)) & (pvi >= pvi_ma), 'PVI_signal'] = 1
    table.loc[(pvi.shift(1) > pvi_ma.shift(1)) & (pvi <= pvi_ma), 'PVI_signal'] = -1
    return table


# -------------------------- TMF指标 --------------------------
def TMF_signal(table, N=20):
    trh = MAX(table['high'], REF(table['close'], 1))
    trl = MIN(table['low'], REF(table['close'], 1))
    ad = IF(table['close'] > REF(table['close'], 1), table['close'] - trl,
            IF(table['close'] < REF(table['close'], 1), table['close'] - trh, 0))
    tmf = MA(ad, N)
    tmf = pd.Series(tmf, index=table.index)

    # 信号规则：TMF上穿0买入
    table['TMF_signal'] = 0
    table.loc[(tmf.shift(1) < 0) & (tmf >= 0), 'TMF_signal'] = 1
    table.loc[(tmf.shift(1) > 0) & (tmf <= 0), 'TMF_signal'] = -1
    return table


# -------------------------- MFI指标 --------------------------
def MFI_signal(table, N=14):
    tp = (table['high'] + table['low'] + table['close']) / 3
    mf = tp * table['volume']
    # mf_pos = SUM(IF(tp >= REF(tp, 1), mf, 0), N)
    # mf_neg = SUM(IF(tp <= REF(tp, 1), mf, 0), N)
    # mfi = 100 - 100 / (1 + mf_pos / mf_neg.replace(0, 0.0001))
    mf_pos = SUM(np.where(tp >= REF(tp, 1), mf, 0), N)
    mf_neg = SUM(np.where(tp <= REF(tp, 1), mf, 0), N)
    # 使用 numpy.where 替换零值
    mf_neg = np.where(mf_neg == 0, 0.0001, mf_neg)
    mfi = 100 - 100 / (1 + mf_pos / mf_neg)

    mfi = pd.Series(mfi, index=table.index)

    # 信号规则：MFI上穿80买入，下穿20卖出
    table['MFI_signal'] = 0
    table.loc[(mfi.shift(1) < 80) & (mfi >= 80), 'MFI_signal'] = 1
    table.loc[(mfi.shift(1) > 20) & (mfi <= 20), 'MFI_signal'] = -1
    return table


# -------------------------- ADOSC指标 --------------------------
def ADOSC_signal(table, N1=10, N2=30):
    ad = CUM_SUM((table['close'] - table['low'] - (table['high'] - table['close'])) * table['volume'] / (
                table['high'] - table['low']).replace(0, 0.0001))
    adosc = EMA(ad, N1) - EMA(ad, N2)
    adosc = pd.Series(adosc, index=table.index)

    # 信号规则：ADOSC上穿0买入
    table['ADOSC_signal'] = 0
    table.loc[(adosc.shift(1) < 0) & (adosc >= 0), 'ADOSC_signal'] = 1
    table.loc[(adosc.shift(1) > 0) & (adosc <= 0), 'ADOSC_signal'] = -1
    return table


# -------------------------- VAO指标 --------------------------
def VAO_signal(table, N1=10, N2=30):
    weighted_vol = table['volume'] * (table['close'] - (table['high'] + table['low']) / 2)
    vao = CUM_SUM(weighted_vol)
    vao_ma1 = MA(vao, N1)
    vao_ma2 = MA(vao, N2)
    vao_ma1 = pd.Series(vao_ma1, index=table.index)
    vao_ma2 = pd.Series(vao_ma2, index=table.index)

    # 信号规则：短期均线上穿长期均线买入
    table['VAO_signal'] = 0
    table.loc[(vao_ma1.shift(1) < vao_ma2.shift(1)) & (vao_ma1 >= vao_ma2), 'VAO_signal'] = 1
    table.loc[(vao_ma1.shift(1) > vao_ma2.shift(1)) & (vao_ma1 <= vao_ma2), 'VAO_signal'] = -1
    return table


# -------------------------- VR指标 --------------------------
def VR_signal(table, N=40):
    av = SUM(IF(table['close'] > REF(table['close'], 1), table['volume'], 0), N)
    bv = SUM(IF(table['close'] < REF(table['close'], 1), table['volume'], 0), N)
    cv = SUM(IF(table['close'] == REF(table['close'], 1), table['volume'], 0), N)
    vr = (av + cv / 2) / (bv + cv / 2)
    vr = pd.Series(vr, index=table.index)

    # 信号规则：VR上穿250买入，下穿300卖出
    table['VR_signal'] = 0
    table.loc[(vr.shift(1) < 250) & (vr >= 250), 'VR_signal'] = 1
    table.loc[(vr.shift(1) > 300) & (vr <= 300), 'VR_signal'] = -1
    return table


# -------------------------- KO指标 --------------------------
def KO_signal(table, N1=34, N2=55):
    typical = (table['high'] + table['low'] + table['close']) / 3
    signed_vol = IF(typical > REF(typical, 1), table['volume'], -table['volume'])
    ko = EMA(signed_vol, N1) - EMA(signed_vol, N2)
    ko = pd.Series(ko, index=table.index)

    # 信号规则：KO上穿0买入
    table['KO_signal'] = 0
    table.loc[(ko.shift(1) < 0) & (ko >= 0), 'KO_signal'] = 1
    table.loc[(ko.shift(1) > 0) & (ko <= 0), 'KO_signal'] = -1
    return table


# -------------------------- EMV指标 --------------------------
def EMV_signal(table, N=20):
    mid_pt_move = (table['high'] + table['low']) / 2 - REF((table['high'] + table['low']) / 2, 1)
    box_ratio = table['volume'] / 1000000 / (table['high'] - table['low']).replace(0, 0.0001)
    emv = MA(mid_pt_move / box_ratio, N)
    emv = pd.Series(emv, index=table.index)

    # 信号规则：EMV上穿0买入
    table['EMV_signal'] = 0
    table.loc[(emv.shift(1) < 0) & (emv >= 0), 'EMV_signal'] = 1
    table.loc[(emv.shift(1) > 0) & (emv <= 0), 'EMV_signal'] = -1
    return table


# -------------------------- MACD指标 --------------------------
def MACD_signal(table, N1=12, N2=26, N3=9):  # N1=12, N2=26, N3=9
    short_ema = EMA(table['close'], N1)
    long_ema = EMA(table['close'], N2)
    dif = short_ema - long_ema
    dea = EMA(dif, N3)
    macd = 2 * (dif - dea)
    macd = pd.Series(macd, index=table.index)
    dif = pd.Series(dif, index=table.index)
    dea = pd.Series(dea, index=table.index)
    table['MACD_signal'] = 0
    table.loc[(dif.shift(1) < dea.shift(1)) & (dif > dea), 'MACD_signal'] = 1
    table.loc[(dif.shift(1) > dea.shift(1)) & (dif < dea), 'MACD_signal'] = -1
    return table


################################混合指标#############################

# -------------------------- MACD_KDJ指标 --------------------------
def MACD_KDJ_signal(table):
    table = MACD_signal(table)
    table = KDJ_signal(table)
    table['MACD_KDJ_signal'] = 0
    table.loc[(table['MACD_signal'] == 1) & (table['KDJ_signal'] == 1), 'MACD_KDJ_signal'] = 1
    table.loc[(table['MACD_signal'] == -1) & (table['KDJ_signal'] == -1), 'MACD_KDJ_signal'] = -1
    return table