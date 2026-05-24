import numpy as np
import pandas as pd


# ------------------ 0级：核心工具函数 --------------------------------------------
def RD(N, D=3):   return np.round(N, D)  # 四舍五入取3位小数


def RET(S, N=1):  return np.array(S)[-N]  # 返回序列倒数第N个值,默认返回最后一个


def ABS(S):      return np.abs(S)  # 返回N的绝对值


def LN(S):       return np.log(S)  # 求底是e的自然对数,


def POW(S, N):    return np.power(S, N)  # 求S的N次方


def SQRT(S):     return np.sqrt(S)  # 求S的平方根


def SIN(S):      return np.sin(S)  # 求S的正弦值（弧度)


def COS(S):      return np.cos(S)  # 求S的余弦值（弧度)


def TAN(S):      return np.tan(S)  # 求S的正切值（弧度)


def MAX(S1, S2):  return np.maximum(S1, S2)  # 序列max


def MIN(S1, S2):  return np.minimum(S1, S2)  # 序列min


def IF(S, A, B):   return np.where(S, A, B)  # 序列布尔判断 return=A  if S==True  else  B


def REF(S, N=1):  # 对序列整体下移动N,返回序列(shift后会产生NAN)
    return pd.Series(S).shift(N).values


def DIFF(S, N=1):  # 前一个值减后一个值,前面会产生nan
    return pd.Series(S).diff(N).values  # np.diff(S)直接删除nan，会少一行


def STD(S, N):  # 求序列的N日标准差，返回序列
    return pd.Series(S).rolling(N).std(ddof=0).values


def SUM(S, N):  # 对序列求N天累计和，返回序列    N=0对序列所有依次求和
    return pd.Series(S).rolling(N).sum().values if N > 0 else pd.Series(S).cumsum().values

def CUM_SUM(S):  # 对序列求累计和，返回序列
    return SUM(S, 0)

def CONST(S):  # 返回序列S最后的值组成常量序列
    return np.full(len(S), S[-1])


def HHV(S, N):  # HHV(C, 5) 最近5天收盘最高价
    return pd.Series(S).rolling(N).max().values


def LLV(S, N):  # LLV(C, 5) 最近5天收盘最低价
    return pd.Series(S).rolling(N).min().values


def HHVBARS(S, N):  # 求N周期内S最高值到当前周期数, 返回序列
    return pd.Series(S).rolling(N).apply(lambda x: np.argmax(x[::-1]), raw=True).values


def LLVBARS(S, N):  # 求N周期内S最低值到当前周期数, 返回序列
    return pd.Series(S).rolling(N).apply(lambda x: np.argmin(x[::-1]), raw=True).values


def MA(S, N):  # 求序列的N日简单移动平均值，返回序列
    return pd.Series(S).rolling(N).mean().values


def EMA(S, N):  # 指数移动平均,为了精度 S>4*N  EMA至少需要120周期     alpha=2/(span+1)
    return pd.Series(S).ewm(span=N, adjust=False).mean().values


def SMA(S, N, M=1):  # 中国式的SMA,至少需要120周期才精确 (雪球180周期)    alpha=1/(1+com)
    return pd.Series(S).ewm(alpha=M / N, adjust=False).mean().values  # com=N-M/M


def WMA(S, N):  # 通达信S序列的N日加权移动平均 Yn = (1*X1+2*X2+3*X3+...+n*Xn)/(1+2+3+...+Xn)
    return pd.Series(S).rolling(N).apply(lambda x: x[::-1].cumsum().sum() * 2 / N / (N + 1), raw=True).values


def DMA(S, A):  # 求S的动态移动平均，A作平滑因子,必须 0<A<1  (此为核心函数，非指标）
    if isinstance(A, (int, float)):  return pd.Series(S).ewm(alpha=A, adjust=False).mean().values
    A = np.array(A);
    A[np.isnan(A)] = 1.0;
    Y = np.zeros(len(S));
    Y[0] = S[0]
    for i in range(1, len(S)): Y[i] = A[i] * S[i] + (1 - A[i]) * Y[i - 1]  # A支持序列 by jqz1226
    return Y


def AVEDEV(S, N):  # 平均绝对偏差  (序列与其平均值的绝对差的平均值)
    return pd.Series(S).rolling(N).apply(lambda x: (np.abs(x - x.mean())).mean()).values


def SLOPE(S, N):  # 返S序列N周期回线性回归斜率
    return pd.Series(S).rolling(N).apply(lambda x: np.polyfit(range(N), x, deg=1)[0], raw=True).values


def FORCAST(S, N):  # 返回S序列N周期回线性回归后的预测值， jqz1226改进成序列出
    return pd.Series(S).rolling(N).apply(lambda x: np.polyval(np.polyfit(range(N), x, deg=1), N - 1), raw=True).values


def LAST(S, A, B):  # 从前A日到前B日一直满足S_BOOL条件, 要求A>B & A>0 & B>=0
    return np.array(pd.Series(S).rolling(A + 1).apply(lambda x: np.all(x[::-1][B:]), raw=True), dtype=bool)


# ------------------   1级：应用层函数(通过0级核心函数实现）使用方法请参考通达信--------------------------------
def COUNT(S, N):  # COUNT(CLOSE>O, N):  最近N天满足S_BOO的天数  True的天数
    return SUM(S, N)


def EVERY(S, N):  # EVERY(CLOSE>O, 5)   最近N天是否都是True
    return IF(SUM(S, N) == N, True, False)


def EXIST(S, N):  # EXIST(CLOSE>3010, N=5)  n日内是否存在一天大于3000点
    return IF(SUM(S, N) > 0, True, False)


def FILTER(S, N):  # FILTER函数，S满足条件后，将其后N周期内的数据置为0, FILTER(C==H,5)
    for i in range(len(S)): S[i + 1:i + 1 + N] = 0 if S[i] else S[i + 1:i + 1 + N]
    return S  # 例：FILTER(C==H,5) 涨停后，后5天不再发出信号


def BARSLAST(S):  # 上一次条件成立到当前的周期, BARSLAST(C/REF(C,1)>=1.1) 上一次涨停到今天的天数
    M = np.concatenate(([0], np.where(S, 1, 0)))
    for i in range(1, len(M)):  M[i] = 0 if M[i] else M[i - 1] + 1
    return M[1:]


def BARSLASTCOUNT(S):  # 统计连续满足S条件的周期数        by jqz1226
    rt = np.zeros(len(S) + 1)  # BARSLASTCOUNT(CLOSE>OPEN)表示统计连续收阳的周期数
    for i in range(len(S)): rt[i + 1] = rt[i] + 1 if S[i] else rt[i + 1]
    return rt[1:]


def BARSSINCEN(S, N):  # N周期内第一次S条件成立到现在的周期数,N为常量  by jqz1226
    return pd.Series(S).rolling(N).apply(lambda x: N - 1 - np.argmax(x) if np.argmax(x) or x[0] else 0,
                                         raw=True).fillna(0).values.astype(int)


def CROSS(S1, S2):  # 判断向上金叉穿越 CROSS(MA(C,5),MA(C,10))  判断向下死叉穿越 CROSS(MA(C,10),MA(C,5))
    return np.concatenate(([False], np.logical_not((S1 > S2)[:-1]) & (S1 > S2)[1:]))  # 不使用0级函数,移植方便  by jqz1226


def LONGCROSS(S1, S2, N):  # 两条线维持一定周期后交叉,S1在N周期内都小于S2,本周期从S1下方向上穿过S2时返回1,否则返回0
    return np.array(np.logical_and(LAST(S1 < S2, N, 1), (S1 > S2)), dtype=bool)  # N=1时等同于CROSS(S1, S2)


def VALUEWHEN(S, X):  # 当S条件成立时,取X的当前值,否则取VALUEWHEN的上个成立时的X值   by jqz1226
    return pd.Series(np.where(S, X, np.nan)).ffill().values


def BETWEEN(S, A, B):  # S处于A和B之间时为真。 包括 A<S<B 或 A>S>B
    return ((A < S) & (S < B)) | ((A > S) & (S > B))


def TOPRANGE(S):  # TOPRANGE(HIGH)表示当前最高价是近多少周期内最高价的最大值 by jqz1226
    rt = np.zeros(len(S))
    for i in range(1, len(S)):  rt[i] = np.argmin(np.flipud(S[:i] < S[i]))
    return rt.astype('int')


def LOWRANGE(S):  # LOWRANGE(LOW)表示当前最低价是近多少周期内最低价的最小值 by jqz1226
    rt = np.zeros(len(S))
    for i in range(1, len(S)):  rt[i] = np.argmin(np.flipud(S[:i] > S[i]))
    return rt.astype('int')


# ------------------   2级：技术指标函数(全部通过0级，1级函数实现） ------------------------------
def DMI(CLOSE,HIGH,LOW,M1=14,M2=6):               #动向指标：结果和同花顺，通达信完全一致
    TR = SUM(MAX(MAX(HIGH - LOW, ABS(HIGH - REF(CLOSE, 1))), ABS(LOW - REF(CLOSE, 1))), M1)
    HD = HIGH - REF(HIGH, 1);     LD = REF(LOW, 1) - LOW
    DMP = SUM(IF((HD > 0) & (HD > LD), HD, 0), M1)
    DMM = SUM(IF((LD > 0) & (LD > HD), LD, 0), M1)
    PDI = DMP * 100 / TR;         MDI = DMM * 100 / TR
    ADX = MA(ABS(MDI - PDI) / (PDI + MDI) * 100, M2)
    ADXR = (ADX + REF(ADX, M2)) / 2
    return PDI, MDI, ADX, ADXR

def AD(CLOSE, HIGH, LOW, VOL):
    """
    计算累积/派发线（AD）指标
    :param CLOSE: 收盘价序列
    :param HIGH: 最高价序列
    :param LOW: 最低价序列
    :param VOL: 成交量序列
    :return: AD指标序列
    """
    # 计算货币流量因子（CMF）
    CMF = (2 * CLOSE - HIGH - LOW) / (HIGH - LOW)
    # 初始化AD序列
    AD = np.zeros(len(CLOSE))
    # 计算第一个AD值
    AD[0] = CMF[0] * VOL[0]
    # 计算后续AD值
    for i in range(1, len(CLOSE)):
        AD[i] = AD[i - 1] + CMF[i] * VOL[i]
    return AD

# 表34:价格动量指标

def DPO(CLOSE, N=20):  # 区间震荡线
    """DPO=CLOSE-REF(MA(CLOSE,N),N/2+1)"""
    return CLOSE - REF(MA(CLOSE, N), N // 2 + 1)


def ER(CLOSE, HIGH, LOW, N=20):  # Elder Ray Index
    """BullPower=HIGH-EMA(CLOSE,N)
       BearPower=LOW-EMA(CLOSE,N)"""
    BullPower = HIGH - EMA(CLOSE, N)
    BearPower = LOW - EMA(CLOSE, N)
    return BullPower, BearPower


def TII(CLOSE, N1=40, M=20, N2=9):  # Trend Intensity Index
    """CLOSE_MA=MA(CLOSE,N1)
       DEV=CLOSE-CLOSE_MA
       DEVPOS=IF(DEV>0,DEV,0)
       DEVNEG=IF(DEV<0,-DEV,0)
       SUMPOS=SUM(DEVPOS,M)
       SUMNEG=SUM(DEVNEG,M)
       TII=100*SUMPOS/(SUMPOS+SUMNEG)"""
    CLOSE_MA = MA(CLOSE, N1)
    DEV = CLOSE - CLOSE_MA
    DEVPOS = MAX(DEV, 0)
    DEVNEG = MAX(-DEV, 0)
    SUMPOS = SUM(DEVPOS, M)
    SUMNEG = SUM(DEVNEG, M)
    return 100 * SUMPOS / (SUMPOS + SUMNEG)


def PO(CLOSE, N1=9, N2=26):  # Price Oscillator
    """PO=(EMA(CLOSE,N1)-EMA(CLOSE,N2))/EMA(CLOSE,N2)*100"""
    EMA_Short = EMA(CLOSE, N1)
    EMA_Long = EMA(CLOSE, N2)
    return (EMA_Short - EMA_Long) / EMA_Long * 100


def MADisplaced(CLOSE, N=20, M=10):  # Displaced Moving Average
    """MADisplaced=REF(MA(CLOSE,N),M)"""
    return REF(MA(CLOSE, N), M)


def T3(CLOSE, N=20, VA=0.7):  # T3指标
    """T3=EMA(T2,N)*(1+VA)-EMA(EMA(T2,N),N)*VA
       T2=EMA(T1,N)*(1+VA)-EMA(EMA(T1,N),N)*VA
       T1=EMA(CLOSE,N)"""
    T1 = EMA(CLOSE, N)
    T2 = EMA(T1, N) * (1 + VA) - EMA(EMA(T1, N), N) * VA
    return EMA(T2, N) * (1 + VA) - EMA(EMA(T2, N), N) * VA


def POS(CLOSE, N=100):  # 位置指标
    """PRICE=(CLOSE-REF(CLOSE,N))/REF(CLOSE,N)
       POS=(PRICE-MIN(PRICE,N))/(MAX(PRICE,N)-MIN(PRICE,N))"""
    PRICE = (CLOSE - REF(CLOSE, N)) / REF(CLOSE, N)
    return (PRICE - MIN(PRICE, N)) / (MAX(PRICE, N) - MIN(PRICE, N))


def PAC(HIGH, LOW, N1=20, N2=20):  # PAC指标
    """UPPER=SMA(HIGH,N1,1)
       LOWER=SMA(LOW,N2,1)"""
    UPPER = SMA(HIGH, N1, 1)
    LOWER = SMA(LOW, N2, 1)
    return UPPER, LOWER


def ADTM(OPEN, HIGH, LOW, N=20):  # ADTM指标
    """DTM=IF(OPEN>REF(OPEN,1),MAX(HIGH-OPEN,OPEN-REF(OPEN,1)),0)
       DBM=IF(OPEN<REF(OPEN,1),MAX(OPEN-LOW,REF(OPEN,1)-OPEN),0)
       ADTM=(SUM(DTM,N)-SUM(DBM,N))/MAX(SUM(DTM,N),SUM(DBM,N))"""
    DTM = IF(OPEN > REF(OPEN, 1), MAX(HIGH - OPEN, OPEN - REF(OPEN, 1)), 0)
    DBM = IF(OPEN < REF(OPEN, 1), MAX(OPEN - LOW, REF(OPEN, 1) - OPEN), 0)
    STM = SUM(DTM, N)
    SBM = SUM(DBM, N)
    return (STM - SBM) / MAX(STM, SBM)


def ZLMACD(CLOSE, N1=20, N2=100):  # ZLMACD指标
    """ZLMACD=(2*EMA(CLOSE,N1)-EMA(EMA(CLOSE,N1),N1))-
              (2*EMA(CLOSE,N2)-EMA(EMA(CLOSE,N2),N2))"""
    EMA1 = 2 * EMA(CLOSE, N1) - EMA(EMA(CLOSE, N1), N1)
    EMA2 = 2 * EMA(CLOSE, N2) - EMA(EMA(CLOSE, N2), N2)
    return EMA1 - EMA2


def TMA(CLOSE, N=20):  # 三重移动平均
    """TMA=MA(MA(MA(CLOSE,N),N),N)"""
    return MA(MA(MA(CLOSE, N), N), N)


def TYP(CLOSE, HIGH, LOW, N1=10, N2=30):  # 典型价格移动平均
    """TYP=(CLOSE+HIGH+LOW)/3
       TYPMA1=EMA(TYP,N1)
       TYPMA2=EMA(TYP,N2)"""
    TYP = (CLOSE + HIGH + LOW) / 3
    return EMA(TYP, N1), EMA(TYP, N2)


def KDJD(CLOSE, HIGH, LOW, N=9, M=3):  # KDJD指标
    """LOW_N=MIN(LOW,N)
       HIGH_N=MAX(HIGH,N)
       Stochastics=(CLOSE-LOW_N)/(HIGH_N-LOW_N)*100
       Stochastics_DOUBLE=(Stochastics-MIN(Stochastics,M))/
                        (MAX(Stochastics,M)-MIN(Stochastics,M))*100
       K=SMA(Stochastics_DOUBLE,3,1)
       D=SMA(K,3,1)"""
    LOW_N = LLV(LOW, N)
    HIGH_N = HHV(HIGH, N)
    Stochastics = (CLOSE - LOW_N) / (HIGH_N - LOW_N) * 100
    denominator = HHV(Stochastics, M) - LLV(Stochastics, M)
    # 检查分母是否接近零或 NaN
    epsilon = 1e-10  # 定义一个极小值
    valid_denominator = ~np.isnan(denominator) & (np.abs(denominator) > epsilon)
    Stochastics_DOUBLE = np.where(valid_denominator, (Stochastics - LLV(Stochastics, M)) / denominator * 100, np.nan)
    K = SMA(Stochastics_DOUBLE, 3, 1)
    D = SMA(K, 3, 1)
    return K, D


def VMA(CLOSE, HIGH, LOW, OPEN, N=20):  # 成交量加权移动平均
    """PRICE=(HIGH+LOW+OPEN+CLOSE)/4
       VMA=MA(PRICE,N)"""
    PRICE = (HIGH + LOW + OPEN + CLOSE) / 4
    return MA(PRICE, N)


def BIAS(CLOSE, N=6):  # 乖离率
    """BIAS=(CLOSE-MA(CLOSE,N))/MA(CLOSE,N)*100"""
    return (CLOSE - MA(CLOSE, N)) / MA(CLOSE, N) * 100


def WMA(CLOSE, N=20):  # 加权移动平均
    """WMA=(N*CLOSE+(N-1)*REF(CLOSE,1)+...+1*REF(CLOSE,N-1))/
          (N*(N+1)/2)"""
    # 生成从 N 到 1 的权重
    weights = np.arange(N, 0, -1)
    weighted_close = np.zeros_like(CLOSE)
    for i in range(N):
        if i == 0:
            weighted_close += weights[i] * CLOSE
        else:
            weighted_close += weights[i] * REF(CLOSE, i)

    # 计算加权和的 N 天累计和
    weighted_sum = SUM(weighted_close, N)
    # 计算权重总和
    total_weight = SUM(weights, N=0)[-1]  # 因为权重是固定序列，N=0 求所有元素和
    return weighted_sum / total_weight


def DDI(CLOSE, HIGH, LOW, N=40):  # DDI指标
    """HL=HIGH+LOW
       HIGH_ABS=ABS(HIGH-REF(HIGH,1))
       LOW_ABS=ABS(LOW-REF(LOW,1))
       DMZ=IF(HL>REF(HL,1),MAX(HIGH_ABS,LOW_ABS),0)
       DMF=IF(HL<REF(HL,1),MAX(HIGH_ABS,LOW_ABS),0)
       DIZ=SUM(DMZ,N)/(SUM(DMZ,N)+SUM(DMF,N))
       DIF=SUM(DMF,N)/(SUM(DMZ,N)+SUM(DMF,N))
       DDI=DIZ-DIF"""
    HL = HIGH + LOW
    HIGH_ABS = ABS(HIGH - REF(HIGH, 1))
    LOW_ABS = ABS(LOW - REF(LOW, 1))
    DMZ = IF(HL > REF(HL, 1), MAX(HIGH_ABS, LOW_ABS), 0)
    DMF = IF(HL < REF(HL, 1), MAX(HIGH_ABS, LOW_ABS), 0)
    DIZ = SUM(DMZ, N) / (SUM(DMZ, N) + SUM(DMF, N))
    DIF = SUM(DMF, N) / (SUM(DMZ, N) + SUM(DMF, N))
    return DIZ - DIF


def HMA(HIGH, N=20):  # 最高价移动平均
    """HMA=MA(HIGH,N)"""
    return MA(HIGH, N)


def SROC(CLOSE, N=13, M=21):  # 平滑ROC
    """EMAP=EMA(CLOSE,N)
       SROC=(EMAP-REF(EMAP,M))/REF(EMAP,M)"""
    EMAP = EMA(CLOSE, N)
    return (EMAP - REF(EMAP, M)) / REF(EMAP, M)


def EXPMA(CLOSE, N=12):  # 指数移动平均
    """EXPMA=EMA(CLOSE,N)"""
    return EMA(CLOSE, N)


def DC(HIGH, LOW, N=20):  # DC指标
    """UPPER=MAX(HIGH,N)
       LOWER=MIN(LOW,N)
       MIDDLE=(UPPER+LOWER)/2"""
    UPPER = HHV(HIGH, N)
    LOWER = LLV(LOW, N)
    return UPPER, LOWER, (UPPER + LOWER) / 2


def VIDYA(CLOSE, N=10):  # VIDYA指标
    """VI=ABS(CLOSE-REF(CLOSE,N))/SUM(ABS(CLOSE-REF(CLOSE,1)),N)
       VIDYA=VI*CLOSE+(1-VI)*REF(CLOSE,1)"""
    VI = ABS(CLOSE - REF(CLOSE, N)) / SUM(ABS(CLOSE - REF(CLOSE, 1)), N)
    return VI * CLOSE + (1 - VI) * REF(CLOSE, 1)


def Qstick(CLOSE, OPEN, N=20):  # Qstick指标
    """Qstick=MA(CLOSE-OPEN,N)"""
    return MA(CLOSE - OPEN, N)


def FB(CLOSE, HIGH, LOW, N=20, PARAM=1.618):  # Fibonacci Bands
    """TR=MAX(HIGH-LOW,ABS(HIGH-REF(CLOSE,1)),ABS(LOW-REF(CLOSE,1)))
       ATR=MA(TR,N)
       MIDDLE=MA(CLOSE,N)
       UPPER1=MIDDLE+1.618*ATR
       UPPER2=MIDDLE+2.618*ATR
       UPPER3=MIDDLE+4.236*ATR
       LOWER1=MIDDLE-1.618*ATR
       LOWER2=MIDDLE-2.618*ATR
       LOWER3=MIDDLE-4.236*ATR"""
    temp_max = MAX(HIGH - LOW, ABS(HIGH - REF(CLOSE, 1)))
    TR = MAX(temp_max, ABS(LOW - REF(CLOSE, 1)))
    ATR = MA(TR, N)
    MIDDLE = MA(CLOSE, N)
    return (MIDDLE + PARAM * ATR, MIDDLE - PARAM * ATR)


def DEMA(CLOSE, N=60):  # 双重指数移动平均
    """DEMA=2*EMA(CLOSE,N)-EMA(EMA(CLOSE,N),N)"""
    EMA1 = EMA(CLOSE, N)
    return 2 * EMA1 - EMA(EMA1, N)


def APZ(CLOSE, HIGH, LOW, N=10, M=20, PARAM=2):  # APZ指标
    """VOL=EMA(EMA(HIGH-LOW,N),N)
       UPPER=EMA(EMA(CLOSE,M),M)+PARAM*VOL
       LOWER=EMA(EMA(CLOSE,M),M)-PARAM*VOL"""
    VOL = EMA(EMA(HIGH - LOW, N), N)
    EMAClose = EMA(EMA(CLOSE, M), M)
    return EMAClose + PARAM * VOL, EMAClose - PARAM * VOL


def ASI(CLOSE, HIGH, LOW, OPEN, N=20, M=20):  # ASI指标
    """A=ABS(HIGH-REF(CLOSE,1))
       B=ABS(LOW-REF(CLOSE,1))
       C=ABS(HIGH-REF(LOW,1))
       D=ABS(REF(CLOSE,1)-REF(OPEN,1))
       K=MAX(A,B)
       R1=A+0.5*B+0.25*D
       R2=B+0.5*A+0.25*D
       R3=C+0.25*D
       R=IF(C>=A & C>=B, R3, IF(A>=B, R1, R2))
       SI=50*(CLOSE-REF(CLOSE,1)+(REF(CLOSE,1)-REF(OPEN,1))+0.5*(CLOSE-OPEN))/R*K/MAX(HIGH-LOW,N)
       ASI=CUMSUM(SI)
       ASIMA=MA(ASI,M)"""
    A = ABS(HIGH - REF(CLOSE, 1))
    B = ABS(LOW - REF(CLOSE, 1))
    C = ABS(HIGH - REF(LOW, 1))
    D = ABS(REF(CLOSE, 1) - REF(OPEN, 1))
    K = MAX(A, B)
    R1 = A + 0.5 * B + 0.25 * D
    R2 = B + 0.5 * A + 0.25 * D
    R3 = C + 0.25 * D
    R = IF((C >= A) & (C >= B), R3, IF(A >= B, R1, R2))
    SI = 50 * (CLOSE - REF(CLOSE, 1) + (REF(CLOSE, 1) - REF(OPEN, 1)) + 0.5 * (CLOSE - OPEN)) / R * K / MAX(HIGH - LOW,
                                                                                                            N)
    ASI = CUM_SUM(SI)
    return ASI, MA(ASI, M)


def Arron(CLOSE, HIGH, LOW, N=20):  # Arron指标
    """HIGH_LEN=BARSLAST(HIGH==HHV(HIGH,N))
       LOW_LEN=BARSLAST(LOW==LLV(LOW,N))
       ArronUp=(N-HIGH_LEN)/N*100
       ArronDown=(N-LOW_LEN)/N*100
       ArronOs=ArronUp-ArronDown"""
    HIGH_LEN = BARSLAST(HIGH == HHV(HIGH, N))
    LOW_LEN = BARSLAST(LOW == LLV(LOW, N))
    ArronUp = (N - HIGH_LEN) / N * 100
    ArronDown = (N - LOW_LEN) / N * 100
    return ArronUp, ArronDown, ArronUp - ArronDown


def KC(CLOSE, HIGH, LOW, N=14, M=20):  # Keltner Channel
    """TR=MAX(ABS(HIGH-LOW),ABS(HIGH-REF(CLOSE,1)),ABS(REF(CLOSE,1)-LOW))
       ATR=MA(TR,N)
       Middle=EMA(CLOSE,M)
       Upper=Middle+2*ATR
       Lower=Middle-2*ATR"""
    temp_max = MAX(ABS(HIGH - LOW), ABS(HIGH - REF(CLOSE, 1)))
    TR = MAX(temp_max, ABS(REF(CLOSE, 1) - LOW))
    ATR = MA(TR, N)
    Middle = EMA(CLOSE, M)
    return Middle + 2 * ATR, Middle - 2 * ATR


def MTM(CLOSE, N=60):  # 动量指标
    """MTM=CLOSE-REF(CLOSE,N)"""
    return CLOSE - REF(CLOSE, N)


def CR(CLOSE, HIGH, LOW, N=20):  # CR指标
    """TYP=(HIGH+LOW+CLOSE)/3
       H=MAX(HIGH-REF(TYP,1),0)
       L=MAX(REF(TYP,1)-LOW,0)
       CR=SUM(H,N)/SUM(L,N)*100"""
    TYP = (HIGH + LOW + CLOSE) / 3
    H = MAX(HIGH - REF(TYP, 1), 0)
    L = MAX(REF(TYP, 1) - LOW, 0)
    return SUM(H, N) / SUM(L, N) * 100


def BOP(CLOSE, OPEN, HIGH, LOW, N=20):  # 平衡交易量
    """BOP=MA((CLOSE-OPEN)/(HIGH-LOW),N)"""
    return MA((CLOSE - OPEN) / (HIGH - LOW), N)


def HULLMA(CLOSE, N=20):  # HULL移动平均
    """X=2*EMA(CLOSE,N//2)-EMA(CLOSE,N)
       HULLMA=EMA(X,INT(SQRT(N)))"""
    X = 2 * EMA(CLOSE, N // 2) - EMA(CLOSE, N)
    return EMA(X, int(np.sqrt(N)))


def COPP(CLOSE, N1=10, N2=20, M=5):  # COPP指标
    """RC=100*((CLOSE-REF(CLOSE,N1))/REF(CLOSE,N1)+(CLOSE-REF(CLOSE,N2))/REF(CLOSE,N2))
       COPP=WMA(RC,M)"""
    RC = 100 * ((CLOSE - REF(CLOSE, N1)) / REF(CLOSE, N1) + (CLOSE - REF(CLOSE, N2)) / REF(CLOSE, N2))
    return WMA(RC, M)


def ENV(CLOSE, N=20, PARAM=0.1):  # 包络线
    """MAC=MA(CLOSE,N)
       UPPER=MAC*(1+PARAM)
       LOWER=MAC*(1-PARAM)"""
    MAC = MA(CLOSE, N)
    return MAC * (1 + PARAM), MAC * (1 - PARAM)


def RSIH(CLOSE, N1=40, N2=20):  # RSIH指标
    """RSI=SMA(MAX(CLOSE-REF(CLOSE,1),0),N1,1)/SMA(ABS(CLOSE-REF(CLOSE,1)),N1,1)*100
       RSI_SIGNAL=EMA(RSI,N2)
       RSIH=RSI-RSI_SIGNAL"""
    RSI = SMA(MAX(CLOSE - REF(CLOSE, 1), 0), N1, 1) / SMA(ABS(CLOSE - REF(CLOSE, 1)), N1, 1) * 100
    RSI_SIGNAL = EMA(RSI, N2)
    return RSI - RSI_SIGNAL


def HLMA(HIGH, LOW, N1=20, N2=20):  # 高低点移动平均
    """HMA=MA(HIGH,N1)
       LMA=MA(LOW,N2)"""
    return MA(HIGH, N1), MA(LOW, N2)


def TSI(CLOSE, N1=25, N2=13):  # TSI指标
    """TSI=EMA(EMA(CLOSE-REF(CLOSE,1),N1),N2)/
          EMA(EMA(ABS(CLOSE-REF(CLOSE,1)),N1),N2)*100"""
    numerator = EMA(EMA(CLOSE - REF(CLOSE, 1), N1), N2)
    denominator = EMA(EMA(ABS(CLOSE - REF(CLOSE, 1)), N1), N2)
    return numerator / denominator * 100


def BIAS36(CLOSE, N=6):  # 三六乖离
    """BIAS36=MA(CLOSE,3)-MA(CLOSE,6)"""
    return MA(CLOSE, 3) - MA(CLOSE, 6)


def UOS(CLOSE, HIGH, LOW, N1=7, N2=14, N3=28):  # UOS指标
    """TH=MAX(HIGH,REF(CLOSE,1))
       TL=MIN(LOW,REF(CLOSE,1))
       TR=TH-TL
       XR=CLOSE-TL
       XRM=SUM(XR,N1)/SUM(TR,N1)
       XRN=SUM(XR,N2)/SUM(TR,N2)
       XRO=SUM(XR,N3)/SUM(TR,N3)
       UOS=100*(XRM*N2*N3+XRN*N1*N3+XRO*N1*N2)/(N1*N2+N1*N3+N2*N3)"""
    TH = MAX(HIGH, REF(CLOSE, 1))
    TL = MIN(LOW, REF(CLOSE, 1))
    TR = TH - TL
    XR = CLOSE - TL
    XRM = SUM(XR, N1) / SUM(TR, N1)
    XRN = SUM(XR, N2) / SUM(TR, N2)
    XRO = SUM(XR, N3) / SUM(TR, N3)
    return 100 * (XRM * N2 * N3 + XRN * N1 * N3 + XRO * N1 * N2) / (N1 * N2 + N1 * N3 + N2 * N3)


def DZRSI(CLOSE, N=14, M=3, PARAM=2):  # 动态RSI
    """RSI=SMA(MAX(CLOSE-REF(CLOSE,1),0),N,1)/SMA(ABS(CLOSE-REF(CLOSE,1)),N,1)*100
       RSI_MIDDLE=MA(RSI,M)
       RSI_UPPER=RSI_MIDDLE+PARAM*STD(RSI,M)
       RSI_LOWER=RSI_MIDDLE-PARAM*STD(RSI,M)"""
    RSI = SMA(MAX(CLOSE - REF(CLOSE, 1), 0), N, 1) / SMA(ABS(CLOSE - REF(CLOSE, 1)), N, 1) * 100
    RSI_MIDDLE = MA(RSI, M)
    return RSI_MIDDLE + PARAM * STD(RSI, M), RSI_MIDDLE - PARAM * STD(RSI, M)


def DZCCI(CLOSE, HIGH, LOW, N=40, M=3, PARAM=2):  # 动态CCI
    """TP=(HIGH+LOW+CLOSE)/3
       CCI=(TP-MA(TP,N))/(0.015*AVEDEV(TP,N))
       CCI_MIDDLE=MA(CCI,M)
       CCI_UPPER=CCI_MIDDLE+PARAM*STD(CCI,M)
       CCI_LOWER=CCI_MIDDLE-PARAM*STD(CCI,M)"""
    TP = (HIGH + LOW + CLOSE) / 3
    CCI = (TP - MA(TP, N)) / (0.015 * AVEDEV(TP, N))
    CCI_MIDDLE = MA(CCI, M)
    return CCI_MIDDLE + PARAM * STD(CCI, M), CCI_MIDDLE - PARAM * STD(CCI, M)


def CMF(CLOSE, HIGH, LOW, VOLUME, N=20):  # 蔡金货币流量
    """CLV=(2*CLOSE-LOW-HIGH)/(HIGH-LOW)
       CMF=SUM(CLV*VOLUME,N)/SUM(VOLUME,N)"""
    CLV = (2 * CLOSE - LOW - HIGH) / (HIGH - LOW)
    return SUM(CLV * VOLUME, N) / SUM(VOLUME, N)


def PPO(CLOSE, N1=12, N2=26, N3=9):  # PPO指标
    """PPO=(EMA(CLOSE,N1)-EMA(CLOSE,N2))/EMA(CLOSE,N2)
       PPO_SIGNAL=EMA(PPO,N3)"""
    PPO = (EMA(CLOSE, N1) - EMA(CLOSE, N2)) / EMA(CLOSE, N2)
    return PPO, EMA(PPO, N3)


def RWI(CLOSE, HIGH, LOW, N=14):  # 随机漫步指标
    """TR=MAX(ABS(HIGH-LOW),ABS(HIGH-REF(CLOSE,1)),ABS(REF(CLOSE,1)-LOW))
       ATR=MA(TR,N)
       RWIH=(HIGH-REF(LOW,1))/(ATR*SQRT(N))
       RWIL=(REF(HIGH,1)-LOW)/(ATR*SQRT(N))"""
    temp_max = MAX(ABS(HIGH - LOW), ABS(HIGH - REF(CLOSE, 1)))
    TR = MAX(temp_max, ABS(REF(CLOSE, 1) - LOW))
    ATR = MA(TR, N)
    RWIH = (HIGH - REF(LOW, 1)) / (ATR * np.sqrt(N))
    RWIL = (REF(HIGH, 1) - LOW) / (ATR * np.sqrt(N))
    return RWIH, RWIL


def ATR(HIGH, LOW, CLOSE, N=14):  # 真实波动幅度均值
    """TR=MAX(ABS(HIGH-LOW),ABS(HIGH-REF(CLOSE,1)),ABS(REF(CLOSE,1)-LOW))
       ATR=MA(TR,N)"""
    temp_max = MAX(ABS(HIGH - LOW), ABS(HIGH - REF(CLOSE, 1)))
    TR = MAX(temp_max, ABS(REF(CLOSE, 1) - LOW))
    return MA(TR, N)


def WAD(CLOSE, HIGH, LOW, VOLUME, N=20):  # 威廉累积离散量
    """TRH=MAX(HIGH,REF(CLOSE,1))
       TRL=MIN(LOW,REF(CLOSE,1))
       AD=IF(CLOSE>REF(CLOSE,1),CLOSE-TRL,IF(CLOSE<REF(CLOSE,1),CLOSE-TRH,0))
       WAD=CUMSUM(AD)
       WADMA=MA(WAD,N)"""
    TRH = MAX(HIGH, REF(CLOSE, 1))
    TRL = MIN(LOW, REF(CLOSE, 1))
    AD = IF(CLOSE > REF(CLOSE, 1), CLOSE - TRL, IF(CLOSE < REF(CLOSE, 1), CLOSE - TRH, 0))
    WAD = CUM_SUM(AD)
    return WAD, MA(WAD, N)


def KST(CLOSE, N1=10, N2=10, N3=10, N4=10, M=9):  # KST指标
    """ROC1=(CLOSE-REF(CLOSE,10))/REF(CLOSE,10)
       ROC2=(CLOSE-REF(CLOSE,20))/REF(CLOSE,20)
       ROC3=(CLOSE-REF(CLOSE,30))/REF(CLOSE,30)
       ROC4=(CLOSE-REF(CLOSE,40))/REF(CLOSE,40)
       KST=MA(ROC1+2*ROC2+3*ROC3+4*ROC4,M)"""
    ROC1 = (CLOSE - REF(CLOSE, 10)) / REF(CLOSE, 10)
    ROC2 = (CLOSE - REF(CLOSE, 20)) / REF(CLOSE, 20)
    ROC3 = (CLOSE - REF(CLOSE, 30)) / REF(CLOSE, 30)
    ROC4 = (CLOSE - REF(CLOSE, 40)) / REF(CLOSE, 40)
    return MA(ROC1 + 2 * ROC2 + 3 * ROC3 + 4 * ROC4, M)


def VI(CLOSE, HIGH, LOW, N=40):  # VI指标
    """TR=MAX(ABS(HIGH-LOW),ABS(LOW-REF(CLOSE,1)),ABS(HIGH-REF(CLOSE,1)))
       VMPOS=ABS(HIGH-REF(LOW,1))
       VMNEG=ABS(LOW-REF(HIGH,1))
       SUMPOS=SUM(VMPOS,N)
       SUMNEG=SUM(VMNEG,N)
       TRSUM=SUM(TR,N)
       VI+=SUMPOS/TRSUM
       VI-=SUMNEG/TRSUM"""
    temp_max = MAX(ABS(HIGH - LOW), ABS(HIGH - REF(CLOSE, 1)))
    TR = MAX(temp_max, ABS(REF(CLOSE, 1) - LOW))
    VMPOS = ABS(HIGH - REF(LOW, 1))
    VMNEG = ABS(LOW - REF(HIGH, 1))
    SUMPOS = SUM(VMPOS, N)
    SUMNEG = SUM(VMNEG, N)
    TRSUM = SUM(TR, N)
    return SUMPOS / TRSUM, SUMNEG / TRSUM


def DMA(CLOSE, N=12):  # 动态移动平均
    """DMA=2/(N+1)*CLOSE+(N-1)/(N+1)*REF(DMA,1)"""
    if isinstance(CLOSE, np.ndarray):
        CLOSE = pd.Series(CLOSE)

        # 初始化 DMA 序列，第一个值等于 CLOSE 的第一个值
    dma = pd.Series(index=CLOSE.index)
    dma.iloc[0] = CLOSE.iloc[0]

    # 从第二个值开始迭代计算 DMA
    for i in range(1, len(CLOSE)):
        dma.iloc[i] = 2 / (N + 1) * CLOSE.iloc[i] + (N - 1) / (N + 1) * dma.iloc[i - 1]

    return dma


def MICD(CLOSE, N=20, N1=10, N2=20, M=10):  # MICD指标
    """MI=CLOSE-REF(CLOSE,1)
       MTMMA=SMA(MI,N,1)
       DIF=MA(REF(MTMMA,1),N1)-MA(REF(MTMMA,1),N2)
       MICD=SMA(DIF,M,1)"""
    MI = CLOSE - REF(CLOSE, 1)
    MTMMA = SMA(MI, N, 1)
    DIF = MA(REF(MTMMA, 1), N1) - MA(REF(MTMMA, 1), N2)
    return SMA(DIF, M, 1)


def PMO(CLOSE, N1=10, N2=40, N3=20):  # PMO指标
    """ROC=(CLOSE-REF(CLOSE,1))/REF(CLOSE,1)*100
       ROC_MA=DMA(ROC,2/N1)
       PMO=DMA(ROC_MA*10,2/N2)
       PMO_SIGNAL=DMA(PMO,2/(N3+1))"""
    ROC = (CLOSE - REF(CLOSE, 1)) / REF(CLOSE, 1) * 100
    ROC_MA = DMA(ROC, 2 / N1)
    PMO = DMA(ROC_MA * 10, 2 / N2)
    return PMO, DMA(PMO, 2 / (N3 + 1))


def RCCD(CLOSE, N=40, N1=20, N2=40, M=40):  # RCCD指标
    """RC=CLOSE/REF(CLOSE,N)
       ARC1=SMA(REF(RC,1),M,1)
       DIF=MA(REF(ARC1,1),N1)-MA(REF(ARC1,1),N2)
       RCCD=SMA(DIF,M,1)"""
    RC = CLOSE / REF(CLOSE, N)
    ARC1 = SMA(REF(RC, 1), M, 1)
    DIF = MA(REF(ARC1, 1), N1) - MA(REF(ARC1, 1), N2)
    return SMA(DIF, M, 1)


def KAMA(CLOSE, N=10, N1=2, N2=30):  # KAMA指标
    """DIRECTION=CLOSE-REF(CLOSE,N)
       VOLATILITY=SUM(ABS(CLOSE-REF(CLOSE,1)),N)
       ER=DIRECTION/VOLATILITY
       FAST=2/(N1+1)
       SLOW=2/(N2+1)
       SMOOTH=ER*(FAST-SLOW)+SLOW
       COF=SMOOTH*SMOOTH
       KAMA=COF*CLOSE+(1-COF)*REF(KAMA,1)"""
    # 确保 CLOSE 是 Pandas 的 Series 对象
    if isinstance(CLOSE, np.ndarray):
        CLOSE = pd.Series(CLOSE)

    length = len(CLOSE)
    # 初始化 KAMA 序列，第一个值等于 CLOSE 的第一个值
    kama = pd.Series(index=CLOSE.index)
    kama.iloc[0] = CLOSE.iloc[0]

    # 计算 ER（Efficiency Ratio）
    change = abs(CLOSE - REF(CLOSE, N))
    volatility = SUM(abs(CLOSE - REF(CLOSE, 1)), N)
    ER = change / volatility

    # 计算平滑常数
    fastest = 2 / (N1 + 1)
    slowest = 2 / (N2 + 1)
    SC = (ER * (fastest - slowest) + slowest) ** 2

    # 从第二个值开始迭代计算 KAMA
    for i in range(1, length):
        kama.iloc[i] = SC.iloc[i] * CLOSE.iloc[i] + (1 - SC.iloc[i]) * kama.iloc[i - 1]

    return kama


def AWS(CLOSE, N=20):  # AWS指标
    """AWS=EMA(EMA(EMA(CLOSE,N),N),N)"""
    return EMA(EMA(EMA(CLOSE, N), N), N)


def ARBR(CLOSE, HIGH, LOW, OPEN, N=26):  # ARBR指标
    """AR=SUM(HIGH-OPEN,N)/SUM(OPEN-LOW,N)*100
       BR=SUM(HIGH-REF(CLOSE,1),N)/SUM(REF(CLOSE,1)-LOW,N)*100"""
    AR = SUM(HIGH - OPEN, N) / SUM(OPEN - LOW, N) * 100
    BR = SUM(HIGH - REF(CLOSE, 1), N) / SUM(REF(CLOSE, 1) - LOW, N) * 100
    return AR, BR


def ADXR(ADX, N=6):  # ADXR指标
    """ADXR=(ADX+REF(ADX,N))/2"""
    return (ADX + REF(ADX, N)) / 2


def SMI(CLOSE, HIGH, LOW, N1=20, N2=20, N3=20):  # SMI指标
    """M=(MAX(HIGH,N1)+MIN(LOW,N1))/2
       D=CLOSE-M
       DS=EMA(EMA(D,N2),N2)
       DHL=EMA(EMA(MAX(HIGH,N1)-MIN(LOW,N1),N2),N2)
       SMI=100*DS/DHL
       SMIMA=MA(SMI,N3)"""
    M = (HHV(HIGH, N1) + LLV(LOW, N1)) / 2
    D = CLOSE - M
    DS = EMA(EMA(D, N2), N2)
    DHL = EMA(EMA(HHV(HIGH, N1) - LLV(LOW, N1), N2), N2)
    SMI = 100 * DS / DHL
    return SMI, MA(SMI, N3)


def SI(CLOSE, HIGH, LOW, OPEN, N=20, M=20):  # SI指标
    """A=ABS(HIGH-REF(CLOSE,1))
       B=ABS(LOW-REF(CLOSE,1))
       C=ABS(HIGH-REF(LOW,1))
       D=ABS(REF(CLOSE,1)-REF(OPEN,1))
       K=MAX(A,B)
       R1=A+0.5*B+0.25*D
       R2=B+0.5*A+0.25*D
       R3=C+0.25*D
       R=IF(C>=A & C>=B, R3, IF(A>=B, R1, R2))
       SI=50*(CLOSE-REF(CLOSE,1)+(REF(CLOSE,1)-REF(OPEN,1))+0.5*(CLOSE-OPEN))/R*K/MAX(HIGH-LOW,N)
       ASI=CUMSUM(SI)
       ASIMA=MA(ASI,M)"""
    A = ABS(HIGH - REF(CLOSE, 1))
    B = ABS(LOW - REF(CLOSE, 1))
    C = ABS(HIGH - REF(LOW, 1))
    D = ABS(REF(CLOSE, 1) - REF(OPEN, 1))
    K = MAX(A, B)
    R1 = A + 0.5 * B + 0.25 * D
    R2 = B + 0.5 * A + 0.25 * D
    R3 = C + 0.25 * D
    R = IF((C >= A) & (C >= B), R3, IF(A >= B, R1, R2))
    SI = 50 * (CLOSE - REF(CLOSE, 1) + (REF(CLOSE, 1) - REF(OPEN, 1)) + 0.5 * (CLOSE - OPEN)) / R * K / MAX(HIGH - LOW,
                                                                                                            N)
    ASI = CUM_SUM(SI)
    return ASI, MA(ASI, M)


def DO(CLOSE, N=20):  # DO指标
    """DO=EMA(EMA(RSI(CLOSE,N),N),N)"""
    RSI = SMA(MAX(CLOSE - REF(CLOSE, 1), 0), N, 1) / SMA(ABS(CLOSE - REF(CLOSE, 1)), N, 1) * 100
    return EMA(EMA(RSI, N), N)


def DBCD(CLOSE, N=5, M=16, T=17):  # DBCD指标
    """BIAS=(CLOSE-MA(CLOSE,N))/MA(CLOSE,N)*100
       BIAS_DIF=BIAS-REF(BIAS,M)
       DBCD=SMA(BIAS_DIF,T,1)"""
    BIAS = (CLOSE - MA(CLOSE, N)) / MA(CLOSE, N) * 100
    BIAS_DIF = BIAS - REF(BIAS, M)
    return SMA(BIAS_DIF, T, 1)


def CV(CLOSE, HIGH, LOW, N=10):  # CV指标
    """H_L_EMA=EMA(HIGH-LOW,N)
       CV=(H_L_EMA-REF(H_L_EMA,N))/REF(H_L_EMA,N)*100"""
    H_L_EMA = EMA(HIGH - LOW, N)
    return (H_L_EMA - REF(H_L_EMA, N)) / REF(H_L_EMA, N) * 100


# 表35:价格反转指标

def KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3):  # KDJ指标
    """LOW_N=LLV(LOW,N)
       HIGH_N=HHV(HIGH,N)
       RSV=(CLOSE-LOW_N)/(HIGH_N-LOW_N)*100
       K=SMA(RSV,M1,1)
       D=SMA(K,M2,1)
       J=3*K-2*D"""
    LOW_N = LLV(LOW, N)
    HIGH_N = HHV(HIGH, N)
    RSV = (CLOSE - LOW_N) / (HIGH_N - LOW_N) * 100
    K = SMA(RSV, M1, 1)
    D = SMA(K, M2, 1)
    J = 3 * K - 2 * D
    return K, D, J


def RMI(CLOSE, N=7):  # RMI指标
    """CLOSEUP=IF(CLOSE>REF(CLOSE,4),CLOSE-REF(CLOSE,4),0)
       CLOSEDOWN=IF(CLOSE<REF(CLOSE,4),REF(CLOSE,4)-CLOSE,0)
       CLOSEUP_MA=SMA(CLOSEUP,N,1)
       CLOSEDOWN_MA=SMA(CLOSEDOWN,N,1)
       RMI=100*CLOSEUP_MA/(CLOSEUP_MA+CLOSEDOWN_MA)"""
    CLOSEUP = IF(CLOSE > REF(CLOSE, 4), CLOSE - REF(CLOSE, 4), 0)
    CLOSEDOWN = IF(CLOSE < REF(CLOSE, 4), REF(CLOSE, 4) - CLOSE, 0)
    CLOSEUP_MA = SMA(CLOSEUP, N, 1)
    CLOSEDOWN_MA = SMA(CLOSEDOWN, N, 1)
    denominator = CLOSEUP_MA + CLOSEDOWN_MA
    # 检查分母是否接近零或 NaN
    epsilon = 1e-10  # 定义一个极小值
    valid_denominator = ~np.isnan(denominator) & (np.abs(denominator) > epsilon)
    return np.where(valid_denominator, 100 * CLOSEUP_MA / denominator, np.nan)


def SKDJ(CLOSE, HIGH, LOW, N=9, M=3):  # SKDJ指标
    """LOW_N=LLV(LOW,N)
       HIGH_N=HHV(HIGH,N)
       RSV=(CLOSE-LOW_N)/(HIGH_N-LOW_N)*100
       K=SMA(RSV,M,1)
       D=SMA(K,M,1)"""
    LOW_N = LLV(LOW, N)
    HIGH_N = HHV(HIGH, N)
    RSV = (CLOSE - LOW_N) / (HIGH_N - LOW_N) * 100
    K = SMA(RSV, M, 1)
    D = SMA(K, M, 1)
    return K, D


def CCI(CLOSE, HIGH, LOW, N=14):  # CCI指标
    """TP=(HIGH+LOW+CLOSE)/3
       CCI=(TP-MA(TP,N))/(0.015*AVEDEV(TP,N))"""
    TP = (HIGH + LOW + CLOSE) / 3
    return (TP - MA(TP, N)) / (0.015 * AVEDEV(TP, N))


def RSI(CLOSE, N=24):  # RSI指标
    """CLOSEUP=SMA(MAX(CLOSE-REF(CLOSE,1),0),N,1)
       CLOSEDOWN=SMA(ABS(CLOSE-REF(CLOSE,1)),N,1)
       RSI=100*CLOSEUP/CLOSEDOWN"""
    CLOSEUP = SMA(MAX(CLOSE - REF(CLOSE, 1), 0), N, 1)
    CLOSEDOWN = SMA(ABS(CLOSE - REF(CLOSE, 1)), N, 1)
    return 100 * CLOSEUP / CLOSEDOWN


def ROC(CLOSE, N=100):  # ROC指标
    """ROC=(CLOSE-REF(CLOSE,N))/REF(CLOSE,N)*100"""
    return (CLOSE - REF(CLOSE, N)) / REF(CLOSE, N) * 100


def WR(CLOSE, HIGH, LOW, N=10, N1=6):  # W&R 威廉指标
    """WR=(HHV(HIGH,N)-CLOSE)/(HHV(HIGH,N)-LLV(LOW,N))*100
       WR1=(HHV(HIGH,N1)-CLOSE)/(HHV(HIGH,N1)-LLV(LOW,N1))*100"""
    WR = (HHV(HIGH, N) - CLOSE) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
    WR1 = (HHV(HIGH, N1) - CLOSE) / (HHV(HIGH, N1) - LLV(LOW, N1)) * 100
    return WR, WR1


def STC(CLOSE, HIGH, LOW, N1=23, N2=50, N=40):  # STC指标
    """MACD=EMA(CLOSE,N1)-EMA(CLOSE,N2)
       V1=LLV(MACD,N)
       V2=HHV(MACD,N)-V1
       FK=IF(V2>0,(MACD-V1)/V2*100,REF(FK,1))
       FD=SMA(FK,N,1)
       V3=LLV(FD,N)
       V4=HHV(FD,N)-V3
       SK=IF(V4>0,(FD-V3)/V4*100,REF(SK,1))
       STC=SMA(SK,N,1)"""
    MACD = EMA(CLOSE, N1) - EMA(CLOSE, N2)
    V1 = LLV(MACD, N)
    V2 = HHV(MACD, N) - V1
    FK = np.full_like(MACD, np.nan)  # 初始化FK为全NaN数组
    FK = IF(V2 > 0, (MACD - V1) / V2 * 100, REF(FK, 1))
    FD = SMA(FK, N, 1)
    V3 = LLV(FD, N)
    V4 = HHV(FD, N) - V3
    SK = np.full_like(FD, np.nan)  # 初始化SK为全NaN数组
    SK = IF(V4 > 0, (FD - V3) / V4 * 100, REF(SK, 1))
    return SMA(SK, N, 1)


def RVI(CLOSE, N1=10, N2=20):  # RVI指标
    """STD=STD(CLOSE,N1)
       USTD=SMA(IF(CLOSE>REF(CLOSE,1),STD,0),N2,1)
       DSTD=SMA(IF(CLOSE<REF(CLOSE,1),STD,0),N2,1)
       RVI=100*USTD/(USTD+DSTD)"""
    std_close = STD(CLOSE, N1)
    USTD = SMA(IF(CLOSE > REF(CLOSE, 1), std_close, 0), N2, 1)
    DSTD = SMA(IF(CLOSE < REF(CLOSE, 1), std_close, 0), N2, 1)
    denominator = USTD + DSTD
    # 检查分母是否接近零或 NaN
    epsilon = 1e-10  # 定义一个极小值
    valid_denominator = ~np.isnan(denominator) & (np.abs(denominator) > epsilon)
    return np.where(valid_denominator, 100 * USTD / denominator, np.nan)


def RSIS(CLOSE, N=120, M=20):  # RSIS指标
    """CLOSE_DIFF_POS=IF(CLOSE>REF(CLOSE,1),CLOSE-REF(CLOSE,1),0)
       RSI=SMA(CLOSE_DIFF_POS,N,1)/SMA(ABS(CLOSE-REF(CLOSE,1)),N,1)*100
       RSIS=(RSI-LLV(RSI,N))/(HHV(RSI,N)-LLV(RSI,N))*100
       RSISMA=EMA(RSIS,M)"""
    CLOSE_DIFF_POS = IF(CLOSE > REF(CLOSE, 1), CLOSE - REF(CLOSE, 1), 0)
    RSI = SMA(CLOSE_DIFF_POS, N, 1) / SMA(ABS(CLOSE - REF(CLOSE, 1)), N, 1) * 100
    RSIS = (RSI - LLV(RSI, N)) / (HHV(RSI, N) - LLV(RSI, N)) * 100
    return EMA(RSIS, M)


# 表36:成交量指标

def MAAMT(VOLUME, N=40):  # 成交额移动平均
    """MAAMT=MA(VOLUME,N)"""
    return MA(VOLUME, N)


def SROCVOL(VOLUME, N=20, M=10):  # 平滑成交量ROC
    """EMAP=EMA(VOLUME,N)
       SROCVOL=(EMAP-REF(EMAP,M))/REF(EMAP,M)"""
    EMAP = EMA(VOLUME, N)
    return (EMAP - REF(EMAP, M)) / REF(EMAP, M)


def PVO(VOLUME, N1=12, N2=26):  # 成交量PVO
    """PVO=(EMA(VOLUME,N1)-EMA(VOLUME,N2))/EMA(VOLUME,N2)"""
    return (EMA(VOLUME, N1) - EMA(VOLUME, N2)) / EMA(VOLUME, N2)


def BIASVOL(VOLUME, N=6):  # 成交量乖离率
    """BIASVOL=(VOLUME-MA(VOLUME,N))/MA(VOLUME,N)*100"""
    return (VOLUME - MA(VOLUME, N)) / MA(VOLUME, N) * 100


def MACDVOL(VOLUME, N1=20, N2=40, N3=10):  # 成交量MACD
    """MACD=EMA(VOLUME,N1)-EMA(VOLUME,N2)
       SIGNAL=MA(MACD,N3)"""
    MACD = EMA(VOLUME, N1) - EMA(VOLUME, N2)
    return MACD, MA(MACD, N3)


def ROCVOL(VOLUME, N=80):  # 成交量ROC
    """ROCVOL=(VOLUME-REF(VOLUME,N))/REF(VOLUME,N)*100"""
    return (VOLUME - REF(VOLUME, N)) / REF(VOLUME, N) * 100


# 表37:价量指标

def VWAP(CLOSE, HIGH, LOW, VOLUME, N=20):  # 成交量加权均价
    """Typical=(HIGH+LOW+CLOSE)/3
       MF=VOLUME*Typical
       VWAP=SUM(MF,N)/SUM(VOLUME,N)"""
    Typical = (HIGH + LOW + CLOSE) / 3
    MF = Typical * VOLUME
    return SUM(MF, N) / SUM(VOLUME, N)


def FI(CLOSE, VOLUME, N=13):  # 资金流量
    """FI=(CLOSE-REF(CLOSE,1))*VOLUME
       FIMA=EMA(FI,N)"""
    FI = (CLOSE - REF(CLOSE, 1)) * VOLUME
    return EMA(FI, N)

def CUM_PROD(S):
    return np.cumprod(S)
def NVI(CLOSE, VOLUME, N=144):  # 负成交量指标
    """NVI_INC=IF(VOLUME<REF(VOLUME,1),1+(CLOSE-REF(CLOSE,1))/CLOSE,1)
       NVI=CUM_PROD(NVI_INC)"""
    NVI_INC = IF(VOLUME < REF(VOLUME, 1), 1 + (CLOSE - REF(CLOSE, 1)) / CLOSE, 1)
    return CUM_PROD(NVI_INC)


def PVT(CLOSE, VOLUME, N1=13, N2=34):  # 价格成交量趋势
    """PVT=(CLOSE-REF(CLOSE,1))/REF(CLOSE,1)*VOLUME
       PVT_MA1=MA(PVT,N1)
       PVT_MA2=MA(PVT,N2)"""
    PVT = (CLOSE - REF(CLOSE, 1)) / REF(CLOSE, 1) * VOLUME
    return MA(PVT, N1), MA(PVT, N2)


def RSIV(VOLUME, CLOSE, N=20):  # 成交量RSI
    """VOLUP=IF(CLOSE>REF(CLOSE,1),VOLUME,0)
       VOLDOWN=IF(CLOSE<REF(CLOSE,1),VOLUME,0)
       SUMUP=SUM(VOLUP,N)
       SUMDOWN=SUM(VOLDOWN,N)
       RSIV=100*SUMUP/(SUMUP+SUMDOWN)"""
    VOLUP = IF(CLOSE > REF(CLOSE, 1), VOLUME, 0)
    VOLDOWN = IF(CLOSE < REF(CLOSE, 1), VOLUME, 0)
    SUMUP = SUM(VOLUP, N)
    SUMDOWN = SUM(VOLDOWN, N)
    return 100 * SUMUP / (SUMUP + SUMDOWN)


def AMV(OPEN, CLOSE, VOLUME, N1=13, N2=34):  # 成交均价
    """AMOV=VOLUME*(OPEN+CLOSE)/2
       AMV1=SUM(AMOV,N1)/SUM(VOLUME,N1)
       AMV2=SUM(AMOV,N2)/SUM(VOLUME,N2)"""
    AMOV = VOLUME * (OPEN + CLOSE) / 2
    AMV1 = SUM(AMOV, N1) / SUM(VOLUME, N1)
    AMV2 = SUM(AMOV, N2) / SUM(VOLUME, N2)
    return AMV1, AMV2


def VRAMT(AMOUNT, CLOSE, N=40):  # 成交金额变异率
    """AV=IF(CLOSE>REF(CLOSE,1),AMOUNT,0)
       BV=IF(CLOSE<REF(CLOSE,1),AMOUNT,0)
       CVS=SUM(IF(CLOSE==REF(CLOSE,1),AMOUNT,0),N)
       VRAMT=(SUM(AV,N)+CVS/2)/(SUM(BV,N)+CVS/2)"""
    AV = IF(CLOSE > REF(CLOSE, 1), AMOUNT, 0)
    BV = IF(CLOSE < REF(CLOSE, 1), AMOUNT, 0)
    CVS = SUM(IF(CLOSE == REF(CLOSE, 1), AMOUNT, 0), N)
    return (SUM(AV, N) + CVS / 2) / (SUM(BV, N) + CVS / 2)


def WVAD(CLOSE, OPEN, HIGH, LOW, VOLUME, N=20):  # 威廉变异离散量
    """WVAD=SUM(((CLOSE-OPEN)/(HIGH-LOW))*VOLUME,N)"""
    return SUM(((CLOSE - OPEN) / (HIGH - LOW)) * VOLUME, N)


def OBV(CLOSE, VOLUME):  # 能量潮
    """OBV=IF(CLOSE>REF(CLOSE,1),VOLUME,IF(CLOSE<REF(CLOSE,1),-VOLUME,0))
       OBV=CUMSUM(OBV)"""
    return CUM_SUM(IF(CLOSE > REF(CLOSE, 1), VOLUME, IF(CLOSE < REF(CLOSE, 1), -VOLUME, 0)))


def CMF(CLOSE, HIGH, LOW, VOLUME, N=20):  # 蔡金货币流量
    """CLV=(2*CLOSE-LOW-HIGH)/(HIGH-LOW)
       CMF=SUM(CLV*VOLUME,N)/SUM(VOLUME,N)"""
    CLV = (2 * CLOSE - LOW - HIGH) / (HIGH - LOW)
    return SUM(CLV * VOLUME, N) / SUM(VOLUME, N)


def PVI(CLOSE, VOLUME, N=40):  # 正成交量指标
    """PVI_INC=IF(VOLUME>REF(VOLUME,1),1+(CLOSE-REF(CLOSE,1))/CLOSE,1)
       PVI=CUM_PROD(PVI_INC)"""
    PVI_INC = IF(VOLUME > REF(VOLUME, 1), 1 + (CLOSE - REF(CLOSE, 1)) / CLOSE, 1)
    return CUM_PROD(PVI_INC)


def TMF(CLOSE, HIGH, LOW, VOLUME, N=20):  # 真实货币流量
    """TRH=MAX(HIGH,REF(CLOSE,1))
       TRL=MIN(LOW,REF(CLOSE,1))
       AD=IF(CLOSE>REF(CLOSE,1),CLOSE-TRL,IF(CLOSE<REF(CLOSE,1),CLOSE-TRH,0))
       TMF=MA(AD,N)"""
    TRH = MAX(HIGH, REF(CLOSE, 1))
    TRL = MIN(LOW, REF(CLOSE, 1))
    AD = IF(CLOSE > REF(CLOSE, 1), CLOSE - TRL, IF(CLOSE < REF(CLOSE, 1), CLOSE - TRH, 0))
    return MA(AD, N)


def MFI(CLOSE, HIGH, LOW, VOLUME, N=14):  # 资金流量指标
    """TYPICAL=(HIGH+LOW+CLOSE)/3
       MF=TYPICAL*VOLUME
       MF_POS=SUM(IF(TYPICAL>=REF(TYPICAL,1),MF,0),N)
       MF_NEG=SUM(IF(TYPICAL<=REF(TYPICAL,1),MF,0),N)
       MFI=100-100/(1+MF_POS/MF_NEG)"""
    TYPICAL = (HIGH + LOW + CLOSE) / 3
    MF = TYPICAL * VOLUME
    MF_POS = SUM(IF(TYPICAL >= REF(TYPICAL, 1), MF, 0), N)
    MF_NEG = SUM(IF(TYPICAL <= REF(TYPICAL, 1), MF, 0), N)
    return 100 - 100 / (1 + MF_POS / MF_NEG)


def ADOSC(AD, N1=10, N2=30):  # 震荡升降指标
    """ADOSC=EMA(AD,N1)-EMA(AD,N2)"""
    return EMA(AD, N1) - EMA(AD, N2)


def VAO(CLOSE, HIGH, LOW, VOLUME, N1=10, N2=30):  # 价量变异率
    """WEIGHTED_VOLUME=VOLUME*(CLOSE-(HIGH+LOW)/2)
       VAO=CUMSUM(WEIGHTED_VOLUME)
       VAO_MA1=MA(VAO,N1)
       VAO_MA2=MA(VAO,N2)"""
    WEIGHTED_VOLUME = VOLUME * (CLOSE - (HIGH + LOW) / 2)
    VAO = CUM_SUM(WEIGHTED_VOLUME)
    return MA(VAO, N1), MA(VAO, N2)


def VR(VOLUME, CLOSE, N=40):  # 成交量变异率
    """AV=SUM(IF(CLOSE>REF(CLOSE,1),VOLUME,0),N)
       BV=SUM(IF(CLOSE<REF(CLOSE,1),VOLUME,0),N)
       CVS=SUM(IF(CLOSE==REF(CLOSE,1),VOLUME,0),N)
       VR=(AV+CVS/2)/(BV+CVS/2)"""
    AV = SUM(IF(CLOSE > REF(CLOSE, 1), VOLUME, 0), N)
    BV = SUM(IF(CLOSE < REF(CLOSE, 1), VOLUME, 0), N)
    CVS = SUM(IF(CLOSE == REF(CLOSE, 1), VOLUME, 0), N)
    return (AV + CVS / 2) / (BV + CVS / 2)


def KO(CLOSE, HIGH, LOW, VOLUME, N1=34, N2=55):  # 知识能量指标
    """TYPICAL=(HIGH+LOW+CLOSE)/3
       VOLUME=IF(TYPICAL>REF(TYPICAL,1),VOLUME,-VOLUME)
       VOLUME_EMA1=EMA(VOLUME,N1)
       VOLUME_EMA2=EMA(VOLUME,N2)
       KO=VOLUME_EMA1-VOLUME_EMA2"""
    TYPICAL = (HIGH + LOW + CLOSE) / 3
    VOLUME_SIGNED = IF(TYPICAL > REF(TYPICAL, 1), VOLUME, -VOLUME)
    VOLUME_EMA1 = EMA(VOLUME_SIGNED, N1)
    VOLUME_EMA2 = EMA(VOLUME_SIGNED, N2)
    return VOLUME_EMA1 - VOLUME_EMA2


def EMV(CLOSE, HIGH, LOW, VOLUME, N=20):  # 简易波动指标
    """EMV=((HIGH+LOW)/2-REF((HIGH+LOW)/2,1))/VOLUME*10000
       EMVMA=MA(EMV,N)"""
    EMV = ((HIGH + LOW) / 2 - REF((HIGH + LOW) / 2, 1)) / VOLUME * 10000
    return MA(EMV, N)


# # 表38:大盘指标
#
# def STIX(UP_STOCK, DOWN_STOCK, N=40):  # 短期指数
#     """STIX=EMA(UP_STOCK/(UP_STOCK+DOWN_STOCK)*100,N)"""
#     TOTAL = UP_STOCK + DOWN_STOCK
#     return EMA(UP_STOCK / TOTAL * 100, N)
#
#
# def MIO(UP_STOCK, DOWN_STOCK, N1=40, N2=80):  # 市场情绪指标
#     """MIO=EMA(UP_STOCK-DOWN_STOCK,N1)-EMA(UP_STOCK-DOWN_STOCK,N2)"""
#     AD = UP_STOCK - DOWN_STOCK
#     return EMA(AD, N1) - EMA(AD, N2)
#
#
# def ADIO(UP_STOCK, DOWN_STOCK, N=40):  # 涨跌差指标
#     """ADIO=MA(UP_STOCK-DOWN_STOCK,N)"""
#     return MA(UP_STOCK - DOWN_STOCK, N)
#
#
# def MCL(UP_STOCK, DOWN_STOCK, N1=40, N2=80):  # 麦克连指标
#     """MCL=EMA(UP_STOCK-DOWN_STOCK,N1)-EMA(UP_STOCK-DOWN_STOCK,N2)"""
#     AD = UP_STOCK - DOWN_STOCK
#     return EMA(AD, N1) - EMA(AD, N2)
#
#
# def ADIPO(UP_STOCK, DOWN_STOCK, N=40):  # 涨跌比率
#     """ADIPO=MA((UP_STOCK-DOWN_STOCK)/(UP_STOCK+DOWN_STOCK)*100,N)"""
#     TOTAL = UP_STOCK + DOWN_STOCK
#     return MA((UP_STOCK - DOWN_STOCK) / TOTAL * 100, N)
#
#
# def ADVR(UP_VOLUME, DOWN_VOLUME, N=10, M=10):  # 涨跌量比
#     """ADVOLUME=MA(UP_VOLUME,N)
#        DEVOLUME=MA(DOWN_VOLUME,N)
#        ADVR=MA(ADVOLUME/DEVOLUME,M)"""
#     ADVOLUME = MA(UP_VOLUME, N)
#     DEVOLUME = MA(DOWN_VOLUME, N)
#     return MA(ADVOLUME / DEVOLUME, M)
#
#
# def ADVPO(UP_VOLUME, DOWN_VOLUME, N=20):  # 成交量差
#     """ADVPO=MA((UP_VOLUME-DOWN_VOLUME)/(UP_VOLUME+DOWN_VOLUME)*100,N)"""
#     TOTAL_VOLUME = UP_VOLUME + DOWN_VOLUME
#     return MA((UP_VOLUME - DOWN_VOLUME) / TOTAL_VOLUME * 100, N)
#
#
# def ADR(UP_STOCK, DOWN_STOCK, N=40):  # 涨跌比率
#     """ADR=MA(UP_STOCK/DOWN_STOCK,N)"""
#     return MA(UP_STOCK / DOWN_STOCK, N)
#
#
# def CVI(UP_VOLUME, DOWN_VOLUME, N=20):  # 累积成交量差
#     """CVI=CUMSUM(UP_VOLUME-DOWN_VOLUME)
#        CVIMA=MA(CVI,N)"""
#     CVI = CUM_SUM(UP_VOLUME - DOWN_VOLUME)
#     return MA(CVI, N)
#
#
# def BT(UP_STOCK, DOWN_STOCK, N=20):  # 布林带
#     """BT=MA(UP_STOCK,N)/MA(UP_STOCK+DOWN_STOCK,N)*100"""
#     TOTAL = UP_STOCK + DOWN_STOCK
#     return MA(UP_STOCK, N) / MA(TOTAL, N) * 100
#
#
# def TRIN(UP_STOCK, DOWN_STOCK, UP_VOLUME, DOWN_VOLUME, N=20):  # 三一指标
#     """TRIN=MA((UP_STOCK/DOWN_STOCK)/(UP_VOLUME/DOWN_VOLUME),N)"""
#     ratio_stock = UP_STOCK / DOWN_STOCK
#     ratio_volume = UP_VOLUME / DOWN_VOLUME
#     return MA(ratio_stock / ratio_volume, N)