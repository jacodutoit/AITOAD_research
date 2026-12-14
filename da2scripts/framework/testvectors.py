"""
AITOAD Test Vectors

Single source of truth for all
automated assessment test cases.
"""


# =========================================================
# Valid Input Vectors
# =========================================================

V01 = {
    "input": "1\n40\n",
    "marks": [40],
    "total": 40,
    "average": 40,
    "highest": 40,
    "passed": 0,
    "failed": 1,
    "status": "poor"
}

V02 = {
    "input": "1\n50\n",
    "marks": [50],
    "total": 50,
    "average": 50,
    "highest": 50,
    "passed": 1,
    "failed": 0,
    "status": "average"
}

V03 = {
    "input": "1\n75\n",
    "marks": [75],
    "total": 75,
    "average": 75,
    "highest": 75,
    "passed": 1,
    "failed": 0,
    "status": "excellent"
}

V04 = {
    "input": "4\n40\n60\n80\n90\n",
    "marks": [40, 60, 80, 90],
    "total": 270,
    "average": 67,
    "highest": 90,
    "passed": 3,
    "failed": 1,
    "status": "average"
}

V05 = {
    "input": "5\n10\n20\n30\n40\n49\n",
    "marks": [10, 20, 30, 40, 49],
    "total": 149,
    "average": 29,
    "highest": 49,
    "passed": 0,
    "failed": 5,
    "status": "poor"
}

V06 = {
    "input": "5\n50\n55\n60\n65\n70\n",
    "marks": [50, 55, 60, 65, 70],
    "total": 300,
    "average": 60,
    "highest": 70,
    "passed": 5,
    "failed": 0,
    "status": "average"
}

V07 = {
    "input": "4\n80\n90\n85\n95\n",
    "marks": [80, 90, 85, 95],
    "total": 350,
    "average": 87,
    "highest": 95,
    "passed": 4,
    "failed": 0,
    "status": "excellent"
}


# =========================================================
# Boundary Vectors
# =========================================================

V08 = {
    "input": "2\n49\n49\n",
    "average": 49,
    "status": "poor"
}

V09 = {
    "input": "2\n50\n50\n",
    "average": 50,
    "status": "average"
}

V10 = {
    "input": "2\n74\n74\n",
    "average": 74,
    "status": "average"
}

V11 = {
    "input": "2\n75\n75\n",
    "average": 75,
    "status": "excellent"
}

V12 = {
    "input": "4\n100\n50\n40\n30\n",
    "highest": 100
}

V13 = {
    "input": "4\n30\n40\n50\n100\n",
    "highest": 100
}

V14 = {
    "input": "4\n90\n90\n90\n90\n",
    "highest": 90
}


# =========================================================
# Integer Division Vectors
# =========================================================

V15 = {
    "input": "2\n50\n51\n",
    "average": 50
}

V16 = {
    "input": "2\n1\n2\n",
    "average": 1
}


# =========================================================
# Validation Vectors
# =========================================================

V17 = {
    "input": "0\n"
}

V18 = {
    "input": "-5\n"
}

V19 = {
    "input": "1\n-1\n"
}

V20 = {
    "input": "1\n101\n"
}

ALL_VECTORS = {
    "V01": V01,
    "V02": V02,
    "V03": V03,
    "V04": V04,
    "V05": V05,
    "V06": V06,
    "V07": V07,
    "V08": V08,
    "V09": V09,
    "V10": V10,
    "V11": V11,
    "V12": V12,
    "V13": V13,
    "V14": V14,
    "V15": V15,
    "V16": V16,
    "V17": V17,
    "V18": V18,
    "V19": V19,
    "V20": V20
}