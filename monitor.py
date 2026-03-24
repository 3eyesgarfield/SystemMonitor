#!/usr/bin/env python3
"""
System Monitor Widget
Compact desktop overlay: CPU / RAM / GPU / VRAM
Install: pip install psutil pynvml
"""

import tkinter as tk
import psutil
import threading
import sys
import ctypes
import subprocess
import webbrowser
import urllib.request
AVATAR_B64 = "iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAYAAABV7bNHAAAtz0lEQVR4nM2cd5hkVbXofydVncqhc+6ZnpwTDDDkMIQaUAQRQZIIek3Pa0AxoD4VxWtWRBRFRESCMAJNDsMQJgcmh56O07kr55P2+6OGHueKAa9e3/6++urUqTr7rPWrtddea4cj8W8q928WwuMBQwgUl4RhQ9EAQ4DqAd1tokoGhUSZkDvKJXMk6d8h5//aTe/rHhSYAk3y41ZDrO+n8+1cP1cl5nWDpEDZMrn8eNf/iuz/0ps8sMkUdfUq6UyB9ePetwXkb5VFDU7MsTKY6SRXnzT1X6bHv6Tip7YmhEdz8Uzc9xehLG/LxGqiAYojPfjcbkqWi0SujKMq+CN+ZM2iVMwSDYfJTOR4daDxL9a1qmMilitZnDu94Z+uzz+1wpe7J0RicA8b7VP+TJn31Y/FJJ8PQ1UoKTbpUoZ0aoIaTwBdCeDIUUqGhCEApSKYZaUp5yeoiQTw626KpTyGbWBYBdaMzvmze5wY2R3TfRFWTmv6p+n1T6no58/3iZeeeoD2Cz9zjNDxny2LGSWT3XsOksqZLDzhNM5cdREzFi4hUFWDpgeQFC/ZrI1h+tB1HQEYBrgUCHtBERlkZ5yuvev54x9/y8trn6dUsmhsqaamvo1oZAqNlzx0zH2nFJ6LzZy7hNPaqv/H+v2PK/jGbx8QuebLjhFw9ZWh2PQ2HyvPWsSihQ34AhKSS+XAwUGeemE7g8MmZ6+8ivdc9wmGLRlD0bGEg3A0vK4gHhmsnEUp0U8hvo37f/N/6dm/g1UX1POOVecgSy4G+7NkykHueWgzu7rGyWWLvO+e+DFynFl3OHbO7Jb/kY7/8MWrtxwSxcwQO6STJ4X63tlSTLPAA/gUcGvg1eHii+H000/A5w2hKGFM08f61w9y/9Mb+cztD9E8fzkBf5jERBqv5qE26OXA9vW89MSv2f7a73l3bDHnnDoN1c4ycKiHvTu6efmlBC9uA60a+iZAAC4NCiZ8co2YlOmsuvFYSdJZNSv4D+n6D1304oER4ZNsVg8edZzfP0OK6YAkYFabi/4+g7nt0FLnor/LIOSDj3xwMY31fny6IBT0cWACbvj+s9xw052sPOMyXIofM59kaGAzX/3CJSxfEOaGy8/EL2y6t/RQ5W7i2cc38IdnDrOwVSNhCV4bsjBU0DQoFsECCsCH/wTSGbXxmKe6ilNq334s9bYveH0gLx4/dLTLfvGDoVj3/gwtDZBOQtgP5Tyceco8unbvYmIQTl6q4xYlJobhve/yMbMjRDTokPNUs1+dx9duf47YOf/Bey65FlUUueqqFVx3zQxOWBygMNZFqj/NtMip/PDrT2Dmdaa1zeXJDVtwuyEyt42RXI5dB+LUhWEkBaGARE9WcMLpZzL/Ky9MynpiqxG7aKr7beksv50fP9NTOAbOpk/PilkjGVbOryEzDLUKnH3cYlYsaOfZZ3dxwoIFvGfVPPr3lajWVU5frPDwXXnM4TTZ3nEi5RyNYg/f+9SpvP7g1xnf/gA3XDifG98xlyh7IL0RPwNU6Rnu+MET6CpMaWtmb9c2ls1VOff8Dvr391EcjvP+82Yxp87NvAi0BGRqgKk1Qe5/75TYm/Ku63d1PtaVEf8SQA/vy4s1fZ5JOF3/dVZsTkszp85fQNfOcZbUwpwGhdef2sYlZy/iupVN7N2wg7Bc5pqLF7J/s0VQ8XL5RQr3/DxPTfsshrp6scf6qHFGuOFdc/jcDV8gtqKGBc0ulk2dSnk4T2EIXnsGPBKcfspMenq6aJvi4oSTp7F79yE6GuC6S5cws95N3/4y5y5vQsvbeIGZDSGs7AQXefYchXQ40PlMb/LvhvR3AXpqSIgtI0ct58NtPbHBrr34hWBqpAUVuOTsFQSxWTEHtry0mnNPCPDuc3T2bTiIVkzwgSsWsXNzFkl4mb8Y1jy1Gz0QxeNE2PHKZij04FNAKo0zdHAvQ7sslMRczKFW1BycdkKYocP7qWuExct87N67D02C669czqKOAC/+8Q0uPwvqfHlmNEJHCDwiRUNQY7B7H9dML05CWtMb7nzp0MjfBelvAuo8LMTaA0fzpve1jsRUx4ZiEV02aK6VWByF/r2vcem5bVz9jgaMIUh37yN20gyuiIWIDwyQHN3PokUu0BzmH99I2oJNuxJs2NRLXW2QGTPruP2OmZxycj3VUTcHd+5jzdO7KaclWqp8uB0JyYALzwtzuCeOS8CN75+GX0vx9OqXecd5cMYJbcyfGqRnL9z0sTOID+wn4LYp5+Joss1FLdlJSM8O1HVuGs7/TUh/FVBnT16Uy8bk53fNMGLCttA1iaqwH13N4A92c/U1dXTvB48YpU5XuOUj0whbMLBtB80hwYKZsGRJmEXH1RBohMdfGUJvgsXnzOS0i2cw76QO6qfVUzWlkWlnnUS4TuWM82dw7YeXYVp99BzKE3S7OWVxG8ZEkY4aOO8UCfKHGB/cz8Wrwsyd4acmaLJuTT+nLoX0+CHamyOU8xnam+oQloHXpfHeWc4kpGK+wPM9fx3SXwWkC4tNA65OgFh7MRbWVUI+L26PD1UPMZFN44gxZEa57J2QGS2RHjpMbmyMeTPq6JjZgOrO4faD486SNUZY81qeGz/YwXGLmwj5Tfxek8HBfRRSI0z0H6DUswOvO4fHk6SU28fipbVceWUbzz87gqqqTO/ooLUlgK4LhCOY1u5GERkCukN8bAgEnH9BA9FIgHw2RSoB06a2Y5dLKJKNWcpxmu9gDOCpw9Wdrr/Rhv7i15sOjYvn+4OdAL+5YUnsQ5eez8uPPUwhk0ZoAU644DK64ybJTBkjBzNb22ivi6JJEj6/hqM5FMijNioEZ0iMlAus3WJzxeU6WrmPYHkQr9lPebiHKtlGyY7jLo5gTXShGeOI4jjFfA41Kig6E1x2XSuPvXCI3tE+attqsDSoaZRxaw4etWINHr/KBe+IULJhJJ4ikzeoqpbw+4IEdC+7tmzmy5//NOedfRL7fnlFBVKPt/PZ/Ym/aEVvCWj9oZR4ZKB60u+sffoJPvmRG/j+d77F177xdboPD9IwfTZ7B8bpO5xFU4Ns2txHuVyked5UilYSU8ogeSy0sBfJ52HdVoeZ88Cj+3H5gqgmFPosgl4fVjqPyOdxWTa6BFYeVA0idZDoG8fr9+Dx6cyZBxu35ImnErhUUHHQJZuQV8XvlSmVLLp6kmzZOczurkEGxlMsPv4kVN3PQ394hOuvv4GqSJRtWzfzmU9/YlLfl4Yjnc/uHntLSG8JKJsrTB7vuuMDsTt/cy+aL8jTz7+AI0t8+OMf412XXoLPF2E84eLRzgxtMyNUt/oYGziEt1bGEyrjCSgk4yX27ioQT4LfH2Fo2CQxpGBYYbxV9RTHTWTLhT/ciFVSscsSkgCrAIP7IRqN4JgqEyMposEQ5QyYmTxVoSCiALLsgDCQcXC5wO0FE+gehvXb49zw8c/w6/sf4Yc/+xUP/bGTK665ns6nX+Cuu+9n511XTfojRXnr+PHPzr54ICmeGwp3Agz+8WsxWdgc3L+bdGKUvt4ubv7cZ3CrCmtffglPZoTEq+u54gwfC2cpNNeU8allcMATASQvWbuBX957iNYOaGqqpam6BdW0EOUsHh18NTpD48NUVddimiaBoE4yNYpbV1EUlVwKCkmBR6khlyqwe8dB0hm48soqFFcRigU40o9YaoiEEWRLd47O9UnW7oEbv/RZHl2zg+s+9ll+fs99bNq8jqlTmlk4bzoArkANjbEvdQJ87DRijdKx6Yj63wH5fL7J40/efDPCLKFJNqowSSeGueeunzIy2EPv/r2ke/pZGgHcboQ7hxww0FQQVsU248kiubJGTzc0TPWwfd8Yh8MakgXT25tw8ga2LVGW2yjZ9YwmxvGWdfJFmdTABLIsMHJAWUdHIpewcYXr2L5jlOVxhdYqHY9SqGTHso4sNMolC8MRuHwQrYNvf+c25p60ip/e8WNu/Mh/8ou77iA+MUpjbQRNd5Mv2vx6V0XfQz2pP7OgYwBtj5vigZ1qJ8CqKcXY+g1bWfvic+zcto70SB9N1V5CHomDe7di5qEpDG2tHrbuTrDi1DDRBi/DXSnqqsCRZbz+enpHZFBg254imh8OHh6kVITetMnm7WMUVcgZYFiQK4DsgnQGCmU4cTnURf34VYnRQ3uQywYt9X7KOmQJIYV0KJXAKIBtYisCze1C95TRZBAGGFl4/aUnOO/SK/nq5/8PittNY0srCoIzzzmbd77rct47y4rdv8/T+WR/uHPTUFkc13g0XzsGUCaTAaIA3PHzO3j+mU7OO+sUvvjZ/6Q+CM1RF+eddhaLpvvo2ZvnjKU+8sN5zjpXYzSeorHOQ0NrkMNdGWpqwwi5hp6BMTIGzJk1i/Mvu5TWmfPB5yMfH0a//z6+8+M1pPIQCMMVV78DPeDjsSceZXB/katuuoXTTziFoCfMxKFh+vbuZd0Lj7Jp73q2dw9RVdtMo9uFoIDhOKguGX/ATX2VQ3NNgtYJWLgoytauBDvWPsD3f3gXTVNn0zs4wcGuHh5/4nF+cdev+dXd9wAdAAQDrmMsaJLU7owhfrtV6wQ4rW4sNnS4n+MXz6XaL5Mc3E9Hrc67zz2e1ioFj51mztRatq0f5tyVXkrZAssWBAjpMpmxNI3VjeQKClveGGHDDpMdh+CO+79LaMYc8HhB0xAYpPJZjl9+IW4vdPeCqoKiQ01diEiVl+eefoKgJ0ApkULXQ5BJ8MYLq7n1y7dxwjJYOF1n/hQPulRGltw4lkYxLzORLjOaNEgUJZ5/PceKlYt5oz/BE2v6uPO+XzP/+LNwtBC2rNPXN0zPwBBLly7llzsq+r9njhVbVKtJx1iQUbYADYDqaJCFs5aRT2bRLIN6P3z0qoto8Ze57IzjqXIV2LNpM5++vgVLy2Lb4JY9YLooFtLcc+8QLe3gCwe57OplbP76OvrHDzN/1jzQXZiqSknSEIrMt777GW679TtURQW5PLhd4PNp/ORHt+F1O5QyA+i6BmYRkeyD8mE8CpxyfCupeD9PvFRCU+G4hQYB3UdNVRVuVdBc7aFUFvisHC0NeZqqwiyYXstnP3Qtd/7uIToWnI7QPHRMbaWmpoZ8MQ+EK37YfbRhTR7J8tEeX5UgmyzgFmUCqsO3/+urDB/Yz0++dh3jB19nSo1O3eIQpewAyQI0tAUoxC1e3ThGQz1c+/45lEwFT0MD46khbv2v4/nez77PJ+oaaFu4GMPxoPmjeLQQl1x6OaeeejJ/ePg5TFslWlXDBbGziYS8OE4CPegCI4czOkx/9xs89OB9fPGzJ9BYC95gPbhUNm7YwL5ui5pAGiuYpyEc5rWXRjn9gkbOO6OZw4d7iVZPY/r0Nrq66/jcx6/j4Wff4PBwAsnlp7ah8ZhmVczljgW0cTgpfr/T3QnwoRXEjIKGT3XwSSpPrv4NTzz8CJ+8+hQm+vcyuyVEafwAQTmLU4aWKCiWl61vjNLaoFNbryGcEp5QAOx+atocJg4O4PPA3jdepratHssdwXI0kqaBKqWoq23m+htvwHFcuF0eTCtLqTiOUZgg6FdJ9fXgQ9B1YCuygGBYo2RM4PVESSSSHH/SCrpDB9i1foTxQxatZznMagdreAjVAw1+iZwzSiopceby2QyMb+ND113Bbx55mUTWJp8tEAp6uWZmMnbP/kjn/Qf9nYdSjugIy5IMIP9JOGQWQZVsol6NQ/t28qmP/B/mdFQzPthDOj4EZh6rnEHVZaqrJYLuCK+/NIqRgWUnraC1uYGRsR7s4jDFbB/JwQMEXDluvHIhnQ90smb1b5HTwwTMAk1hP3XRBsbiQ1iWg1tzAQr5ZBLd48er2JQmhnFR4oUnH+H3v32Fi9+xgFDAhYzBSNd+4iNDjPT3UxuOsnRRDS2N8PRTCeqnBpiM/UyBSzKwC0mMfAJVmOzZuoU7fvBdQgEv46MjeFTwefRJDrZlHLUgn+6Z/MIq5dFUmBhNcOePf4gC9HVP0BH2MiRKJOuaiYbCFHMJPMEAg4cyDHbBFe+bSzHeT8k6TGNrFfGxMcLVgAmlnE1DsMT1FzXxyOpnGd2/m1PPvgQ1Woe3qYFQXTPCsACbvW+sJxzS0IpFxgZ3U0oNctftd2Nl4CMfOI6mKi+H9uyiudmD6hhMr62ia38Pqq+KqDeEf4rGay8OMb8/S1OjD2QDo2SSyubRg/U8es8OaqY2UswO8d1vf5vjTzmHhikzsB3QFGWSg+NYRwFp6lH/E/J50bBYs2Ytqx/9A1UatE8JsWZtmmsv9tB9eAilwU19TRXxwTivvwrz54C/xk/fgQ3UNrjBLmCWoZQE04CG2iijQz0sa51GdJXKy+v7+OmXfsTcFfVMPeks6qfOI5cSVIfqCOk68sQEG3e9xIFda3n9xRHOP8vF3I4puMtJtEKOabUB4kNd+D1gjRfpiPiRVC99vcO4tSDzF8Ir6yEW05Ali6KjEKpt4Qe/PMjUKRLr9gwR8mn0xDPc9q1v8buH/kAyW8A0LKDSzStHkEi7RpLivn2V1OI/llqxgEclm4jz2U/8B2uefJiWiAR5hxULINEPV73Lx/QmL63NYfp3d3PPHTZXXlGN4p0gXAWhOj/p8RyhCJhZoOhD0/wQVBjrGyJU1YTsCrH7YA97Dhd5fg/ggVIaWutqGRkYwylCbRg6WmHJPJ32hgh1VRHG+g5RWxcGvwBrAsoOTgZkL0CIbNGNSZC+w6OsfjzLde9vIBRxEWmu59lnNxAvw2tbYXsXTF84l+c37EOtquc3Dz3KrLlzMS0H3evjO+ulToDr5xdiMuJoEmsZZYxsgrHuN3jlsYeY1+TmwtMX0hAAqQjLF0DPgTxCSIyMZli/1WbBXFAdL5rQ8Lr9DHXnKvQlHdMARY2CCJAZiFMTrcEtuxkfGKYxHOHkRbO49Mw2FjdF0XNw4YlLcIbhynM7uOK8abxn5SLmNDcTUjQSfQPUtrVjxtPYvWNQVCAFsgZoGvmMgWWoFIsaslrFlKmwY+8wJipDQ4exjvTOyVGInRYmP7Cb0+c3My1qsfru7xDWygQ8kM9nJ3lIsorsONrkCZdLptZn88jPvsJ7Tw5x8WIf9dZ+3rkc2l1wxhydK86ux2uVsW03+w+AR9XQygGGDjr07jFxE2FsBFJxlaypkxQ2aUUm767jcNpP76hGyqhhb5eJXYpCWqHZE2JqCH7zo6c5+3gvSskkNZKm5+AYPb05xpMq2XKAwYNJhKuBQjmKMxGiVNIxHRcH95uURJie/jxDAyUycUFN1Ev3QbCtHEFvmeWLdKY1wjtOhouWRZjmgo+eN5XzpxpsePBBNGsAFxlU95/4IVlB1f/EQZeySeIjB3jqd6/w+++fSXn8AIVsnpnTp+EUxgi4JbCyRMJRRiwfcQPisofVG3YjqaBO2IjuMm4/lA7kyBXBcIZAhmwajBKMjVaS2eooDD8+Tm0tzJvdjBRQKagW47bNwd39SAoMjUK50s1SXw/5NNRWQ0MUSrlKHaYAjwfi24epjoTJppOMj6eYNaee7oECurcaRctRSk1QF4aOU3USYz1cfi601yVR51UzNJLk0bt/xPnX3owpPIDviKN2UHXfUWI1QZUnf3svJ8yCqWHIFcvIAQ9GupfqaBA8KiM9aWRZJ+7ojMrw4niGmQuW0NzWhOSCiWyCvvEx9h3qZd0mk1weIlFYuqSBUG2IdX37GBuD2z9/LYvmzeVwVxdb1m9kz9Aoo1FwTJl3Xn01x604iWSxyCtbN/Opz92HlICGRljSPI1Xk1leeXWUxgBccLyHefXtmKpD3hdBrVZpbClz3x83Ma0dhpJeQqaE41QR8hgEawPYpSFa6iFd2kn7tBUcl/fx298+xMprP4+muSd56C4V1Tw6Jo9HcfPk6se47OwFxIdGUUom1S21jA0XmUhmkXMu1FAU219Hb08Bdx0sOv08Vpy5iqkdHQSbmsmnUxQtQSJdYtnylYTrAvT1ZYnmvPTs2MeiBdOx+g5y8sXvpqk2ytyTz2TxqWeydfM2bvjgt/jub75PVV0jnkgVLdFmmk45n8/8+D484TD9h1IUe0sUchbNJ86ie9M+brt/DVophbu+HmwbMml2rnkBpSbE6gee53BKxlHCVPu8pLP9JONDNNcq2JZN0bDJxhPU1E9hYHg7/QND1M5sneShSiBbRwcP2b1jgL6eDHsPxBkYE5TVRroHbbTquYwZVby6K89QIUB/0s0LG3vpHoS9e7qojVQh2Q5WMo0vVE91VRsz2mbz5c98jnLSZM60dvr39OOyFFKDY6y+737a6tpQLUFpYgzJdkiOTzCjTWXv9t14cFEVjFLIpHGVBQ//6l7CeIhUh8h0jxE0XOR6Erzw3BM4Xh9OXTV5I4NQihxO9yHqvby8dwspGQ7nBSM5nfFCFYeTYfpGvQxMBJC8TWiBZrbt7mMsnsbrc/HE40/iOEc7LbtcRA16jwJat3kjyaLFeF7wyJo9rDxrFmnDwGNmWbb8FOZc0gyaG+o7OO76CP3dE9z0qc+xe+c2Tj/rTMqlLGpRwxEa8WSBT930ca64/N384hd3EY/HmT2rg2vedwmaZmOkxnDpGpqiYzkqTzz+DF/+8ld45JHVnHjiCnzJEG6fh7xVYtXppzNt9e954IGHmBiL01BdzztjFxGtqcK0BS6XD1MxSBSz4HExXkjRO5Fk9Uu/wucPg65DJg1j/ZAc4o8P303ClNmweYCirVFI9yEpLh5++BHe99Ev8mbSLgsT1aNngCAAr21fw3DJQdRX8+LTQySC+2ib34JXCOY1N8Ks2Vi9eyHRi9pSTbhB5+Of/A9+ffe9eEIKJ5+/ktGhA9Q1NVHj9ZLL7iJYpfOFL38ARfVhFFK4ZAurlMcV0MmPx0mnLW6//W7Klko8VaC7f4C77vklN3z0RuqCDUiKTUbkaGnV+fhn3kMQDzkjTdgVpmwWcWv1jIyOUFMdYiQ+QU93P9+89dt87Zs34Wuuojw2gNtRwLGgJgi1UfTWpWzq6uGFbTB/psbgyBDptMm+rv0YxRJQsRrdrSLncoOTFrT9jU0YArbv20fTTHh5GxwcT3Hqu96Np6mJkcOHUMMB0DVSo91IisPxp5zArIWzeeqFp1i75ikUj00qN0yuNIA74ODyOSiqTT4/hMsrY9h5CuUMSDaH9h3ic++/iZNalvHzr/yEmcF2fvX121ncMotbP/UFRvd3EVZkRDaJShadPCo5HGMCGKOUGyE10kdIURnv76PvwEHu/83dvOfSCznx5BPJJftx+WUKTpaCKFAyCxQyBZaesYr+hEO6BLm8QWLCJDkBZhkK+aOZvCZLyJFw1eSJwz0DuBxQDAfZAlWAW9PpOthNLm/iCJViWTA6kiBc3Yxpy5QdwTUfupGqpiZ+dvfdPP/yKySLJQbjScYyWUZTaTJ2CUOS6B8aIVMsURSChx94kJ9956dcNO10jremEu1WmaPNQt+TZ4VvJsd5pvKrz32X4df2YPbEMQ8n0NIGdiGNz5HJx8eRSkXy4/2UUgP07t3MXbffxqLZbdxww9Vkx3rQFZt0Kk4uk0bTNHa8sYuyadPV1Y2qe4lEIZ+ywICAGzQJdm3fNslDOBZqqXTUCUl5iZADbd4ILmccrQZCZZORXXvYaWQpZpNcuHIlYb2Gb9z0TRYsO4mzzzsLYRa54fqrmLuhg3vv+x2vv76eCy+6BI8vS9Bfw6F9/fhcHnweFxt3bOPVV54j6NW55spLeehTDxAYlmlvb6ahrY5MIcmDTz3IofFu/vOrN3HnD39K05xWZi+bT+PUJjS3hmGWsAwTyRFk4mn+8MhDxBPDfOiD13D8WSsgF0cUC+w/2Mfdd/2SW7/6DbrfOEBuLM6+iQ3Ex5PkhrvwybBoZj3PvjyCTwVZgOzYRwFZdmWcYzwlxPe2VxYobFsViF2yogM5fwBv0GF/osyJKxewu3s/F6xaxauvbKB16iJe2jTA7CULOf/CZVTPbIRcgWw2j6r5WPPKRh544HGGRxJ4PRFkAY5tEgy4WH7cHM45+wTa2+vR8i5G1+W59dPf5sSTjqOhuZ4NW9aRNjN87OaPUz97CgTdbNyxiadfeYkde3eSzxVRVRVFlpHsEo0NHi5/9yqWLluEtyqEk5pAdusgVH73k1/y9OpNLF88FalsMadjCru3b6SuOoBMmfhomtmts/jdo/sY1VTeGLW47LHKyrQvnWTFvC5NUgGcox0ZcxurmVPlwRfw0djs4ezaEGt37iDdBfXvLDGzOshdtz9B7PJ3cdyihYR0Cya6we0lEPaBo7Dy1BM594xzkYM1ZEeSBKprQHYwJvoxzDj+iAYeB9wOdcub+OIvPs/P7/wpf1j9B85ZeSrXXn41etgNHWEoZll66iKWnHUckqwgSQrCBmE4OE4BmSSqywKrRHliHFkI7FyGQrLAqjNW4slLvPDYRi46Zx61aokhUaROKTJ7ViOjkRLCKDB/mk7QrmLcPJqHpdPpSk8GUBblyS9a6mxC+gRTag1qqotUe0Y5YbbEFRdC9/ZO2qryrDpdYbR7LQEtiSylOXhwK+XcCHhKpFPdWHISOSJIje8hELXIZ7spZg7hqlXxt1aD18JMD5DL9TJRPgAtRY5/1wJ2TcC0kxshmiM4w8foodcwpTFQUshKGlmkEMUJnNw4cimJZpZQFTdmUSGflrGKPjRRgyaqoKBipnPs2bSR05b5Of34RpTyXk5dJDGrEUJiiKnRMmG5yOyWBtpqI5QzmaPN60gSLwMIKT/5heVkKRTiyFIRnDS2maKm2kMkBAvm1lMTMFmxqIWtL0+wb/MaBg91M7V1GpLtkOntJhTx4FKLpId3Eq6SKJeG8PlNPF4op0YojfZipTNIjoIwHKI+NyN9B3jqj/dz2gnw8H2/RzLTZA8foDooozkZSulhkkM9ZCb6ka0Mmi6QNQeJIlZuDMnKYhfL+PQg8b4J+vb04bJldm3ewKG9sGRhPbnkLkKeDM1NPiIekAqg2xIBRcKDiY5NOnG0JUUikYpffvNEJj0hvrmtqhNg+W3u2Mxag7p6BSOo4KryYcsG6VSeKp8PSYqwv6fM/U+Mc82nLqS2vQ1Fh5JTIFoTJFAbBknGdASaHqSYKWGXJXS3D1VWKBeL2EYZr9Cwhwrc9cM72LVjhBlzfOzek+ec2FQWLF/I9EVzyNllPNEQSjgCAoxsEbNg4NbcqB4Z1ASOaZIec3CJEB41iiiUeX1tJz/+zvN87IN+Fs+tJj/WS13EDwWZ/GgBI6+i2n4y6TL7h8vsLgQY/uJEJ8DNS7KxYDB47LSP9SfN7LDpQStomGUvds4m5PGge9xEwx52rJsg5M8zZ3ob550Ad9z6OO+46kSWLF+Ex60iCjbl8TRFYaCoLlLlOF5PCBUPhWQS2dJQUEglMgwMHOaV3/2exCGLD1w0i6raKha19PDUc93Y2RGqvCrR1kZKIxPkhxPILh23y4dX1XBKNlYuQ6F0GEmYRMId9O/rJTm6k93btvHKSwd4/3tDTG+Okh0bJeTzMzqUQ3GCWFYNg2Nl6mvb2Dmym7GCxOF0iTfTdpd6dAhoEpAiH81Bnu0ucNZx83jl9TeIBCVOXFxFPtHFCQvaqPJPEPSAXx7hjCV15IxxXn1yHZvXruOsVacwc8EcxoYSCE2hqb2VfCqOrijg2OQm0jgli1K2yMb1G9jwzBuc1A5nvBOmThNIapaA30dVJMrWPQlu/fxDXHPjEgKReiJ1begBP0KGgmOBUFAlF2o2gNctkezvZ/f69by+bh9GCVauUDhuzhSs3Diy7cMwPThmFYNJi/G0xLb9KYyuLvKEydoaa3cOcNER/d360cH7Y1YyOOWs+MI6fyfAYxdIsY56N3PaImx/bYRP3NBC/94Bbnj/PMgPgpMENUhRamVHV5y1rw2ztxuqm+GUM2fRMXc+subC7fUyPj6OCki2wfpX17L2hRx1NXDpuVE6QlnqgxKS7sc2BIatYuJiIlNiNF7g/oeL1NTB1JkB2qfPpbquGU0PYtlgmyVEJsX2La+zeXsKIcPCxbB0URt1QTcYOR68Z4hrr2wjk3e47YcDvPPKWXzhB/u49Iq5PPzMbqpaGkmV4ZQ7BjsBvjh/POarqpXeElBmoiC+uauy1PfeM+VYS62OYhaZ3gxhN0xvgRntMs21LhprPXhcgsRYiprqOmzhY/f+Qba+UaZnAMYnIJGuDHTZDpSObFCZMQOWL9NoaY6iOnnqPQIcC8cGWyjILh1J81K2VYqmIJUz6R0YY+d+i0O9kMxUth0orspUtbCgvg5mzISZsxtoa67CrwukUhonn8FMF/F5o/zh8VGqWj3c31mkfUk1j740Qf3UIAcPZXAkeF9nJf659eRyTFL1twYEkBkrim/u0TsBnrzEEwspJYIaVPtg/nS46NzZVPkNFJEjNTZKa5NGOWciHBndU0vJ9DORMLEtH75AlENdPTQ01uAPaBSLo9hOknBYxueTwCphFkoIGyQZNLcGigvDBsMSmELGH6qmZAmKpo0pZBwhUzYssvki+WKJSLCKYChQWfZn5simhnGKecIaRD0uMhMG0ep6ugdy3H5vDjMI2/rADMBQGtJ5+MiRbQtfmDsc89c0/vX1QZr/6KnReIkpUzQCwuS46X7aqmXqJRd9W/Yysz1IMOClMFpAUkGWHOzCOLq7SHOdC7uUJZ/vZfnSagqpbuyyRTQSAE8QilmKyRxINh6PhC0ECJBkE9M2sS1QFfDoHnK5PgQSiiSjyAooKn6XTFVARsaDXSxjF4qIgoFHh7qgqzI4kc0jUgZRj0rq0AhSyc3VF7fzs0d6Wb6oibW7RvDqHmoaQpP6+qqq/zuOt96rMdzfJX7U3dEJsOcqJTanKUi1muO0he2QHWBeexS3VCJfTiJFZFwBFVVVsI0SpilQlYqCyFDMVYZjJAlKlcVneHQNye0GbEyziKKCrAKShGMJDLvye80tYzkOiqIgqwoOAtOwsCyBJUBxJAJaNVgyjm1gGnnssoEwQDNBtiozxSULsmaUrrjMnoSbPeOQkMKs2b6H969xOgG+dmI+prr9f8bjLdco1rccncyfc6/duXNnioULT2JsJMfESJlsEkb7C9iGD83bSN+4we6uIuNZgcvnQfWqoAAKeFp1JL1iq3q1irdKo2CbpHM5DNukWAbTBGEDtkACXDJINpQyDrIBTsGmnDQoxk3MjEAugx8IaApiIoEYS+Akc2hlBa8WxOv24zgymTzEMyBpTYwkBKq7Drc7Cuhs3757Eg6A4vLwVuUv7nwRRkF8/vWKw7ZvXRzbt247Szs05jRH6N05xsXnTWU03g9hCX+Nl6qwjq46yE4eWRRxqQJNrijvdoMjQdGs/CVunwayhlkq4/MqYFtYhkO5DKoMbs8RayoLHKfCWpKPSCsBDjg2yCYgB6EkYRgWecuhYEHJFBQLNuUiaGqAobESB/oL1HYs4NktXXQnTR5bu4VvJed3AnzjNGKy9NZbpf7q1iDTEOKW1ytZfu/N82Ob1+2iToXlC7x07y5w6YUt9OwbYGaHSmtTNR7Nwuc2qYm4cKtlysUMSOByVRZGIckYDphCBklFUSRcGKiyQJIkHMfBsQSyAEXRQHVDuQw2IORKu5MUEAJME9sExRMlPpwga6vgj9I1HGfL7hKSCtNnTWX71m66B6BlWpSNuxIsOHkZ33v4cT6/ub4T4JYTyzGPW/+LHP4qoPGsEFU++MLaCqSnL3XHChOVaZBFzVCegDk1UOeH6qhENKQSCchEgxLhkIzfA4ZZwOUGVXchqwq2pCKQQHWjKgKzlEaRHBDyEUBOpVdzJEDGo3krze/IZ0kAtsA0bSzLIZHKYys63aMl3uiFtAAtrDA8YbNjD3h9UFOvseGQSX0NtM9fROMt245YjhkrW+DR/vIe/L+5uWzDus1idXnpZFt95nQpNrMBRAn8FjQolZGLmihMafURDsoIO4vuhkiwErNoLlArK1uwRcUgkCqLO/1BDUmy0WQNRdGQUXAcsMsOluVgFisxkuRUzmODbQtsw8a2bUzTJpFzKGguikqA7b1x1u8EW4H2jiCDoxnGkuANwvSF8wl8bcekLp9fOhYLBOr+KoO/a/fduQuniyU/PDBZcfoSKTajyYcPC7VQRjYg4IeGOj8et0wxn8ExQXdX/kG1Et4gKxU4b44/OXJlkkTIlSDSpaloioZtC8pFi3LJQliVFiUsCSGkCiBL4FgV/1TIQaTax4HhPE9uhXFgVhNE6+sZS2YpFA30YITaljbiX9w4qcPJI3fGYpd/6G/q/3dvT/zwbJ8I3ZGbvMEFX/DHVPK4AlTCfgsUAbIEMiqSpCALKBTLqFrFghT1yGKDI85WSJXfO1SWmyhKZbLOsir7T8sl0F2AqAyHCgGOA8KpHEsCdFljdMwkY0Coxos3Wk/BFCRSWYolC9NyqGlp59Wb35iUfd1lntiasdLfpfvb2r9550l+0XtrdvJGl39JigXqKw8jQQbLBEX2ork8CEehVCqTy2YAgaRUYgqHSg9k2ZV37IqikgSyXHkJUanLPhIPSVKlJxPiT+Ac+T2OhGlV5ugdFCy7knT7vT4CgRDjE0me/tZRmV1fmhH76isH/2693/am3ucubRAvfnRo8oY3/FKK+UMaHr8H1a0gqSApDoZVplgs4fV6wJFwHBlhSTimhFUWWGUH25BIDOeQnYpl2HblJURFeUmqnH/zWAiwjgw6yDIIBQoWSG43slQxL12W8KoylMuUC/Dg14/ufm66ORj76Lrs29L5H9oW/uBKXcxri3DvlUdB3fyiHlM0AS4bFBtZA0WTsSwHCRVZuJAlD4rjRTguHFMBE1SnMr5cKpXIZrPkcjnK5crMgqJAMX8soGMAqpA2QdVl3IoKhoFkgBv47U1HwcS+IcXWH4RP9759ff/hBwv8+kzE+ae18oPT+iYF+fIWNSarAkcSCEmADLImI5ABGQcJWXYhoSKhoKCAZWMZJsJxkFAwTZNiroBhVK4SVmVS1DIr77Zd8VG2UXn3BsAqg2KBLoEqZH7yQfuoG7i7Mbbt4DDXvv6P6fo/fjRF7jse8Y1lhWMeCfG1fUoMwJYdhHQkhJEkhARCUiprsmUFGQm3S8UxLSQhI8kywhCUSgaWYaOgYJuiMothCRzTqThpy8Y0Kz5M2CDMSu71oyvFMXJce09tbObd4/+eR1P8aSl/TxayKnHLAusYAf9vlxJzEDhSJR5CliYBSYqKjISmSAghkFAqbcqWoWxUImoUHNNB2ALbFpXg0ZFwbIFlWdiOhbBNbjvtWDA3P+yNFUyF+jtz//6Hm/xpsX6sCCFL3DLX/LNH13y5W4lVuh4FZBlZVpEkCcsyUCQJWapMBgpHQrwZTToCYR2xoCPduixkHAduWZT+s3t8/RUt5pQVtK+X//96PM5/L9bPZCEkuGWm/WdKvFm+OhiIvZl/ybKMJElUhsVlcASO5YDtVIJDR3DLjNxfrOuWfVJMNUH72D9fn38JoDdL8WcV/yxJ8NXp4i8q+I+UW/f5YxYmRQyCH/rX6fEvBfSnJf8LhCRLlaalyHyltfS2gH35gBaTkVCkyp5W+Ubjf0X2/zVA/72Y9/qEkCXKtoPmdqFIYFlWJSCQZSTLwTAMZOEghMDzAfvfIuv/A7gNHveYEjIEAAAAAElFTkSuQmCC"

# ─── DPI 感知 ─────────────────────────────────────────────────────────────────
if sys.platform == 'win32':
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# ─── DPI 倍率 ─────────────────────────────────────────────────────────────────
_SCALE = 1.0
if sys.platform == 'win32':
    try:
        hdc = ctypes.windll.user32.GetDC(0)
        dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
        ctypes.windll.user32.ReleaseDC(0, hdc)
        _SCALE = dpi / 96.0
    except Exception:
        pass

def sc(n: int) -> int:
    return max(1, round(n * _SCALE))

# ─── 抑制子进程控制台窗口 ──────────────────────────────────────────────────────
if sys.platform == 'win32':
    _orig_Popen_init = subprocess.Popen.__init__
    def _popen_no_window(self, *a, **kw):
        kw.setdefault('creationflags', subprocess.CREATE_NO_WINDOW)
        _orig_Popen_init(self, *a, **kw)
    subprocess.Popen.__init__ = _popen_no_window

# ─── GPU 支持检测 ─────────────────────────────────────────────────────────────
_GPU_LIB = None
_gputil  = None
_nvml    = None

try:
    import pynvml as _nvml
    _nvml.nvmlInit()
    _GPU_LIB = 'pynvml'
except Exception:
    try:
        import GPUtil as _gputil
        _GPU_LIB = 'gputil'
    except ImportError:
        pass

# ─── 多语言 ───────────────────────────────────────────────────────────────────
LANGS = {
    'en': {
        'toggle_top': 'Toggle Always on Top',
        'op100': 'Opacity 100%',
        'op85':  'Opacity 85%',
        'op60':  'Opacity 60%',
        'language': 'Language',
        'refresh': 'Refresh Rate',
        'exit':  'Exit',
        'about': 'About',
        'close': 'Close',
        'about_link': 'github.com/3eyesgarfield',
    },
    'zh': {
        'toggle_top': '切换置顶',
        'op100': '透明度 100%',
        'op85':  '透明度 85%',
        'op60':  '透明度 60%',
        'language': '语言',
        'refresh': '刷新速度',
        'exit':  '退出',
        'about': '关于',
        'close': '关闭',
        'about_link': 'github.com/3eyesgarfield',
    },
    'ja': {
        'toggle_top': '最前面に固定',
        'op100': '不透明度 100%',
        'op85':  '不透明度 85%',
        'op60':  '不透明度 60%',
        'language': '言語',
        'refresh': '更新速度',
        'exit':  '終了',
        'about': 'について',
        'close': '閉じる',
        'about_link': 'github.com/3eyesgarfield',
    },
}

REFRESH_OPTIONS = [
    ('0.5s',  500),
    ('1s',   1000),
    ('1.5s', 1500),
    ('2s',   2000),
    ('5s',   5000),
]

# ─── 颜色主题 ─────────────────────────────────────────────────────────────────
C = {
    'bg':      '#0d1117',
    'surface': '#161b22',
    'border':  '#30363d',
    'text':    '#e6edf3',
    'muted':   '#8b949e',
    'green':   '#3fb950',
    'yellow':  '#e3b341',
    'red':     '#f85149',
    'blue':    '#79c0ff',
    'track':   '#21262d',
    'purple':  '#bc8cff',
}

FONT      = 'Segoe UI'
FONT_SIZE = round(8 * max(1.0, _SCALE * 0.85))


def bar_color(pct: float, override: str = None) -> str:
    if override:
        return override
    if pct < 60:  return C['green']
    if pct < 85:  return C['yellow']
    return C['red']


def fmt_bytes(n: float) -> str:
    g = n / 1073741824
    if g >= 1:
        return f'{g:.1f}G'
    return f'{n / 1048576:.0f}M'


# ─── 横向进度条行 ─────────────────────────────────────────────────────────────
class BarRow(tk.Frame):

    def __init__(self, parent, label: str, color_override: str = None):
        super().__init__(parent, bg=C['bg'])
        self.color_override = color_override
        self._bar_h = sc(6)
        self._pct   = -1.0

        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, minsize=sc(130))

        lbl = tk.Label(self, text=label, fg=C['muted'], bg=C['bg'],
                       font=(FONT, FONT_SIZE), width=5, anchor='w')
        lbl.grid(row=0, column=0, padx=(0, sc(6)))

        self._canvas = tk.Canvas(self, height=self._bar_h,
                                 bg=C['bg'], highlightthickness=0)
        self._canvas.grid(row=0, column=1, sticky='ew')

        self._val_lbl = tk.Label(self, text='', fg=C['muted'], bg=C['bg'],
                                 font=(FONT, FONT_SIZE), anchor='e')
        self._val_lbl.grid(row=0, column=2, padx=(sc(6), 0), sticky='ew')

        self._canvas.bind('<Configure>', self._on_resize)
        self._bar_w = 0

    def _on_resize(self, event):
        self._bar_w = event.width
        self._draw()

    def _draw(self):
        c = self._canvas
        w, h = self._bar_w, self._bar_h
        if w <= 0:
            return
        c.delete('all')
        c.create_rectangle(0, 0, w, h, fill=C['track'], outline='')
        filled = int(w * max(0.0, min(1.0, self._pct / 100)))
        if filled > 0:
            col = bar_color(self._pct, self.color_override)
            c.create_rectangle(0, 0, filled, h, fill=col, outline='')

    def set(self, pct: float, val_text: str = ''):
        pct = max(0.0, min(100.0, float(pct)))
        changed = (pct != self._pct)
        self._pct = pct

        if changed:
            self._draw()
            col = bar_color(pct, self.color_override) if pct > 0 else C['muted']
            self._val_lbl.config(fg=col)

        self._val_lbl.config(text=val_text if val_text else f'{pct:.0f}%')


# ─── About 弹窗 ───────────────────────────────────────────────────────────────
class AboutWindow(tk.Toplevel):
    GITHUB_USER = '3eyesgarfield'
    GITHUB_URL  = 'https://github.com/3eyesgarfield'
    AVATAR_SIZE = 72

    def __init__(self, parent, lang: str):
        super().__init__(parent)
        t = LANGS[lang]

        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.configure(bg=C['bg'])
        self.resizable(False, False)
        self.grab_set()

        self._dx = self._dy = 0
        self._img_ref = None

        self._build(t)

        self.update_idletasks()
        pw = parent.winfo_x() + parent.winfo_width() // 2
        ph = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        self.geometry(f'+{pw - w // 2}+{ph - h // 2}')

    def _build(self, t):
        W = sc(220)

        # ── 标题栏 ──
        bar = tk.Frame(self, bg=C['surface'], height=sc(22))
        bar.pack(fill='x')
        bar.pack_propagate(False)
        tk.Label(bar, text=t['about'], fg=C['muted'], bg=C['surface'],
                 font=(FONT, FONT_SIZE, 'bold')).pack(side='left', padx=sc(8))
        x = tk.Label(bar, text=' ✕ ', fg=C['muted'], bg=C['surface'],
                     font=(FONT, FONT_SIZE), cursor='hand2')
        x.pack(side='right', padx=sc(2))
        x.bind('<Button-1>', lambda _: self.destroy())
        x.bind('<Enter>',    lambda _: x.config(fg=C['red']))
        x.bind('<Leave>',    lambda _: x.config(fg=C['muted']))
        for w in (bar,):
            w.bind('<Button-1>',  self._drag_start)
            w.bind('<B1-Motion>', self._drag_move)

        tk.Frame(self, bg=C['border'], height=1).pack(fill='x')

        # ── 内容区 ──
        body = tk.Frame(self, bg=C['bg'], width=W)
        body.pack(padx=0, pady=0)

        # 头像（内嵌，即时显示）
        av_size = sc(self.AVATAR_SIZE)
        try:
            self._img_ref = tk.PhotoImage(data=AVATAR_B64)
            # 缩放到 DPI 适配尺寸
            orig = 72
            zoom   = max(1, av_size // orig)
            shrink = max(1, orig // av_size)
            if zoom > 1:
                self._img_ref = self._img_ref.zoom(zoom)
            elif shrink > 1:
                self._img_ref = self._img_ref.subsample(shrink)
            av_canvas = tk.Canvas(body, width=av_size, height=av_size,
                                  bg=C['bg'], highlightthickness=0)
            av_canvas.pack(pady=(sc(18), sc(10)))
            av_canvas.create_image(av_size // 2, av_size // 2, image=self._img_ref)
        except Exception:
            av_canvas = tk.Canvas(body, width=av_size, height=av_size,
                                  bg=C['bg'], highlightthickness=0)
            av_canvas.pack(pady=(sc(18), sc(10)))
            av_canvas.create_text(av_size // 2, av_size // 2,
                                  text='?', fill=C['muted'],
                                  font=(FONT, av_size // 2))

        # 用户名
        tk.Label(body, text=self.GITHUB_USER,
                 font=(FONT, FONT_SIZE + 3, 'bold'),
                 fg=C['text'], bg=C['bg']).pack()

        # 分隔线
        tk.Frame(body, bg=C['border'], height=1).pack(
            fill='x', padx=sc(24), pady=sc(10))

        # GitHub 链接
        link = tk.Label(body, text='github.com/' + self.GITHUB_USER,
                        font=(FONT, FONT_SIZE),
                        fg=C['blue'], bg=C['bg'], cursor='hand2')
        link.pack()
        link.bind('<Button-1>', lambda _: webbrowser.open(self.GITHUB_URL))
        link.bind('<Enter>', lambda _: link.config(
            font=(FONT, FONT_SIZE, 'underline')))
        link.bind('<Leave>', lambda _: link.config(font=(FONT, FONT_SIZE)))

        # 关闭按钮
        btn_frame = tk.Frame(body, bg=C['bg'])
        btn_frame.pack(pady=sc(16))
        btn = tk.Label(btn_frame, text=t['close'],
                       font=(FONT, FONT_SIZE),
                       fg=C['muted'], bg=C['surface'],
                       padx=sc(20), pady=sc(5),
                       cursor='hand2', relief='flat')
        btn.pack()
        btn.bind('<Button-1>', lambda _: self.destroy())
        btn.bind('<Enter>', lambda _: btn.config(fg=C['text'], bg=C['border']))
        btn.bind('<Leave>', lambda _: btn.config(fg=C['muted'], bg=C['surface']))

    def _drag_start(self, e):
        self._dx = e.x_root - self.winfo_x()
        self._dy = e.y_root - self.winfo_y()

    def _drag_move(self, e):
        self.geometry(f'+{e.x_root - self._dx}+{e.y_root - self._dy}')


# ─── 主窗口 ───────────────────────────────────────────────────────────────────
class MonitorApp(tk.Tk):
    REFRESH_MS = 1500

    def __init__(self):
        super().__init__()

        self._W = sc(320)
        self._H = sc(152)
        self._lang        = 'en'
        self._refresh_ms  = 1500

        self.withdraw()
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.attributes('-alpha', 0.93)
        self.configure(bg=C['bg'])

        sw = self.winfo_screenwidth()
        self.geometry(f'{self._W}x{self._H}+{sw - self._W - sc(20)}+{sc(20)}')

        self._dx = self._dy = 0
        self._topmost = True

        self._build_ui()
        self.deiconify()
        self.after(200, self._set_no_activate)
        self._refresh()

    def _t(self, key: str) -> str:
        return LANGS[self._lang][key]

    # ── 界面构建 ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar_h = sc(22)
        bar = tk.Frame(self, bg=C['surface'], height=bar_h)
        bar.pack(fill='x')
        bar.pack_propagate(False)

        dot = tk.Label(bar, text='●', fg=C['blue'], bg=C['surface'],
                       font=(FONT, FONT_SIZE))
        dot.pack(side='left', padx=(sc(7), sc(2)), pady=sc(2))

        title_lbl = tk.Label(bar, text='System Monitor',
                             fg=C['muted'], bg=C['surface'],
                             font=(FONT, FONT_SIZE, 'bold'))
        title_lbl.pack(side='left')

        gpu_name = self._get_gpu_name()
        if gpu_name:
            tk.Label(bar, text=f'  {gpu_name}',
                     fg=C['border'], bg=C['surface'],
                     font=(FONT, max(6, FONT_SIZE - 1))).pack(side='left')

        self._pin_lbl = tk.Label(bar, text='📌', fg=C['blue'], bg=C['surface'],
                                  font=(FONT, FONT_SIZE), cursor='hand2')
        self._pin_lbl.pack(side='right', padx=sc(2))
        self._pin_lbl.bind('<Button-1>', self._toggle_topmost)
        self._pin_lbl.bind('<Enter>', lambda _: self._pin_lbl.config(fg=C['text']))
        self._pin_lbl.bind('<Leave>', lambda _: self._pin_lbl.config(
            fg=C['blue'] if self._topmost else C['muted']))

        x_btn = tk.Label(bar, text=' ✕ ', fg=C['muted'], bg=C['surface'],
                         font=(FONT, FONT_SIZE + 1), cursor='hand2')
        x_btn.pack(side='right', padx=sc(2))
        x_btn.bind('<Button-1>', lambda _: self.quit())
        x_btn.bind('<Enter>',    lambda _: x_btn.config(fg=C['red']))
        x_btn.bind('<Leave>',    lambda _: x_btn.config(fg=C['muted']))

        for w in (bar, dot, title_lbl):
            w.bind('<Button-1>',  self._drag_start)
            w.bind('<B1-Motion>', self._drag_move)

        tk.Frame(self, bg=C['border'], height=1).pack(fill='x')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=sc(10), pady=sc(6))

        self.r_cpu  = BarRow(body, 'CPU')
        self.r_ram  = BarRow(body, 'RAM',  color_override=C['blue'])
        self.r_gpu  = BarRow(body, 'GPU')
        self.r_vram = BarRow(body, 'VRAM', color_override=C['purple'])

        for row in (self.r_cpu, self.r_ram, self.r_gpu, self.r_vram):
            row.pack(fill='x', pady=sc(2))

        self._menu = tk.Menu(self, tearoff=False,
                             bg=C['surface'], fg=C['text'],
                             activebackground=C['border'],
                             activeforeground=C['text'],
                             bd=1, relief='solid')
        self._build_menu()
        self.bind('<Button-3>',
                  lambda e: self._menu.tk_popup(e.x_root, e.y_root))

    def _build_menu(self):
        self._menu.delete(0, 'end')
        t = LANGS[self._lang]

        self._menu.add_command(label=t['toggle_top'], command=self._toggle_topmost)
        self._menu.add_separator()
        self._menu.add_command(label=t['op100'],
                               command=lambda: self.attributes('-alpha', 1.0))
        self._menu.add_command(label=t['op85'],
                               command=lambda: self.attributes('-alpha', 0.85))
        self._menu.add_command(label=t['op60'],
                               command=lambda: self.attributes('-alpha', 0.60))
        self._menu.add_separator()

        lang_menu = tk.Menu(self._menu, tearoff=False,
                            bg=C['surface'], fg=C['text'],
                            activebackground=C['border'],
                            activeforeground=C['text'])
        lang_menu.add_command(label='English',  command=lambda: self._set_lang('en'))
        lang_menu.add_command(label='中文',      command=lambda: self._set_lang('zh'))
        lang_menu.add_command(label='日本語',    command=lambda: self._set_lang('ja'))
        self._menu.add_cascade(label=t['language'], menu=lang_menu)

        refresh_menu = tk.Menu(self._menu, tearoff=False,
                               bg=C['surface'], fg=C['text'],
                               activebackground=C['border'],
                               activeforeground=C['text'])
        for label, ms in REFRESH_OPTIONS:
            marker = '✓ ' if ms == self._refresh_ms else '   '
            refresh_menu.add_command(
                label=f'{marker}{label}',
                command=lambda m=ms: self._set_refresh(m))
        self._menu.add_cascade(label=t['refresh'], menu=refresh_menu)

        self._menu.add_separator()
        self._menu.add_command(label=t['about'], command=self._show_about)
        self._menu.add_command(label=t['exit'],  command=self.quit)

    def _set_lang(self, lang: str):
        self._lang = lang
        self._build_menu()

    def _set_refresh(self, ms: int):
        self._refresh_ms = ms
        self._build_menu()

    def _show_about(self):
        AboutWindow(self, self._lang)

    # ── 拖拽 ──────────────────────────────────────────────────────────────────

    def _drag_start(self, e):
        self._dx = e.x_root - self.winfo_x()
        self._dy = e.y_root - self.winfo_y()

    def _drag_move(self, e):
        self.geometry(f'+{e.x_root - self._dx}+{e.y_root - self._dy}')

    def _set_no_activate(self):
        if sys.platform != 'win32':
            return
        GWL_EXSTYLE      = -20
        WS_EX_NOACTIVATE = 0x08000000
        try:
            hwnd  = ctypes.windll.user32.GetParent(self.winfo_id())
            if hwnd == 0:
                hwnd = self.winfo_id()
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE,
                                                style | WS_EX_NOACTIVATE)
        except Exception:
            pass

    def _toggle_topmost(self, _event=None):
        self._topmost = not self._topmost
        self.attributes('-topmost', self._topmost)
        self._pin_lbl.config(fg=C['blue'] if self._topmost else C['muted'])

    # ── GPU 名称 ──────────────────────────────────────────────────────────────

    @staticmethod
    def _get_gpu_name() -> str:
        try:
            if _GPU_LIB == 'gputil' and _gputil:
                gs = _gputil.getGPUs()
                if gs:
                    n = gs[0].name
                    return n.replace('NVIDIA ', '').replace('GeForce ', '')[:22]
            elif _GPU_LIB == 'pynvml' and _nvml:
                h = _nvml.nvmlDeviceGetHandleByIndex(0)
                n = _nvml.nvmlDeviceGetName(h)
                if isinstance(n, bytes):
                    n = n.decode()
                return n.replace('NVIDIA ', '').replace('GeForce ', '')[:22]
        except Exception:
            pass
        return ''

    # ── 数据采集 ──────────────────────────────────────────────────────────────

    @staticmethod
    def _gather():
        cpu = psutil.cpu_percent(interval=0.5)

        # ── CPU 温度 ────────────────────────────────────────────
        cpu_temp = None
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                for key in ('coretemp', 'k10temp', 'cpu_thermal', 'cpu-thermal',
                            'acpitz', 'it8686', 'nct6775'):
                    if key in temps:
                        entries = temps[key]
                        pkg = [e for e in entries
                               if e.label in ('Package id 0', 'Tctl',
                                              'CPU Temperature', '')]
                        cpu_temp = (pkg[0].current if pkg
                                    else max(e.current for e in entries))
                        break
        except Exception:
            pass



        m       = psutil.virtual_memory()
        ram     = m.percent
        ram_sub = f'{fmt_bytes(m.used)}/{fmt_bytes(m.total)}  {ram:.0f}%'

        gpu = vram = 0.0
        gpu_temp = None
        gpu_sub  = 'N/A' if _GPU_LIB is None else '0%'
        vram_sub = 'N/A' if _GPU_LIB is None else ''

        try:
            if _GPU_LIB == 'gputil' and _gputil:
                gs = _gputil.getGPUs()
                if gs:
                    g        = gs[0]
                    gpu      = g.load * 100
                    vram     = g.memoryUsed / g.memoryTotal * 100
                    gpu_temp = g.temperature
                    gpu_sub  = f'{gpu:.0f}%'
                    vram_sub = f'{g.memoryUsed/1024:.1f}/{g.memoryTotal/1024:.0f}G  {vram:.0f}%'
            elif _GPU_LIB == 'pynvml' and _nvml:
                h        = _nvml.nvmlDeviceGetHandleByIndex(0)
                ut       = _nvml.nvmlDeviceGetUtilizationRates(h)
                mi       = _nvml.nvmlDeviceGetMemoryInfo(h)
                gpu      = float(ut.gpu)
                vram     = mi.used / mi.total * 100
                gpu_temp = _nvml.nvmlDeviceGetTemperature(h, _nvml.NVML_TEMPERATURE_GPU)
                gpu_sub  = f'{gpu:.0f}%'
                vram_sub = f'{fmt_bytes(mi.used)}/{fmt_bytes(mi.total)}  {vram:.0f}%'
        except Exception:
            pass

        cpu_sub = (f'{cpu_temp:.0f}°C    {cpu:.0f}%' if cpu_temp is not None
                   else f'{cpu:.0f}%')
        if gpu_sub not in ('N/A',) and gpu_temp is not None:
            gpu_sub = f'{gpu_temp:.0f}°C    {gpu:.0f}%'

        return cpu, cpu_sub, ram, ram_sub, gpu, gpu_sub, vram, vram_sub
    # ── 刷新循环 ──────────────────────────────────────────────────────────────

    def _refresh(self):
        def worker():
            data = self._gather()
            try:
                self.after(0, self._apply, data)
            except tk.TclError:
                pass

        threading.Thread(target=worker, daemon=True).start()
        self.after(self._refresh_ms, self._refresh)

    def _apply(self, data):
        cpu, cpu_sub, ram, ram_sub, gpu, gpu_sub, vram, vram_sub = data
        self.r_cpu.set(cpu,  cpu_sub)
        self.r_ram.set(ram,  ram_sub)
        self.r_gpu.set(gpu,  gpu_sub)
        self.r_vram.set(vram, vram_sub)


# ─── 入口 ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    MonitorApp().mainloop()
