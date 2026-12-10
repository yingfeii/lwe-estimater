
LWEconf = [
    ["LWE" , "LWE and its variants"],
    ["Problem", str , "LWE" ,"RLWE" , "MLWE"],
    ["AttackType" ,str , "PrimeAttack" , "DualAttack"],
    ["Dimension n", int],
    ["Mod_q", int],
    ["k" , int],
    ["Instance_Num m", int],
    ["Dist_Type(s)" , str , "Binomial" , "Gaussian" , "Ternary" , "Uniform"],
    ["Dist_Parameter(s)" , float],
    ["Dist_Type(e)" , str , "Binomial" , "Gaussian" , "Ternary" , "Uniform"],
    ["Dist_Parameter(e)" , float],
    ["Security" , int]
]

SISconf = [
    ["SIS" , "SIS and its variants"],
    ["Problem", str , "SIS" ,"MSIS"],
    ["Instance_Num  n" , int],
    ["Secret_Dim m" , int],
    ["" , int],
    ["Mod_q" , int],
    ["Norm_Type" , str , "2_Norm" , "infty_Norm"],
    ["expected norm" , int],
    ["Security" , int]
]

LWRconf = [
    ["LWR" , "LWR and its variants"],
    ["Problem",str , "LWR", "RLWR" , "MLWR"],
    ["AttackType" ,str , "PrimeAttack" , "DualAttack"],
    ["Dimension n", int],
    ["Mod_q" , int],
    ["k" , int],
    ["Instance_Num m" , int],
    ["p" , int],
    ["Dist_Type(s)" , str , "Binomial" , "Gaussian" , "Ternary" , "Uniform"],
    ["Dist_Parameter(s)" , float],
    ["Security" , int]
]

NTRUconf = [
    ["NTRU" , "NTRU"],
    # ["攻击类型",str, "私钥恢复","明文恢复","签名伪造"],
    ["PolyDegreen" , int],
    ["Mod_q" , int],
    ["多项式Dist_Type", str , "Binomial", "Ternary", "Gaussian"],
    ["多项式Dist_Parameter" ,float],
    ["Security" , int]
]