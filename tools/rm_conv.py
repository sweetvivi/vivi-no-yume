"""删掉转换中间文件 CG_P_03_conv.png。"""

import os

P = "img/pictures/CG_P_03_conv.png"
if os.path.exists(P):
    os.remove(P)
    print("已删除", P)
else:
    print("不存在")
