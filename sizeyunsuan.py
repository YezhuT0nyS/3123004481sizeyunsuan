import sys
import math
import random
import argparse
import re
from fractions import Fraction as PyFraction  # 用于辅助计算


class Fraction:
    """分数处理类，支持真分数、带分数的表示和运算"""

    def __init__(self, numerator=0, denominator=1, integer=0):
        # 处理分母为0的情况
        if denominator == 0:
            raise ValueError("分母不能为0")

        # 初始化属性
        self.integer = integer
        self.numerator = numerator
        self.denominator = denominator
        self.simplify()  # 自动化简

    def simplify(self):
        """化简分数为最简形式"""
        # 处理分母符号
        if self.denominator < 0:
            self.numerator *= -1
            self.denominator *= -1

        # 转换为假分数计算
        total_num = self.integer * self.denominator + self.numerator
        self.integer = 0
        self.numerator = total_num

        # 处理分子为0的情况
        if self.numerator == 0:
            self.denominator = 1
            return

        # 约分
        common_divisor = math.gcd(abs(self.numerator), self.denominator)
        self.numerator //= common_divisor
        self.denominator //= common_divisor

        # 转换回带分数
        if abs(self.numerator) >= self.denominator:
            self.integer = self.numerator // self.denominator
            self.numerator = self.numerator % self.denominator

        # 确保分子为非负数
        if self.numerator < 0:
            self.integer -= 1
            self.numerator = self.denominator + self.numerator

    def to_improper(self):
        """转换为假分数"""
        return (self.integer * self.denominator + self.numerator, self.denominator)

    @classmethod
    def from_string(cls, s):
        """从字符串解析分数"""
        s = s.strip()

        # 带分数格式 (如 2'3/5)
        if "'" in s:
            integer_part, frac_part = s.split("'", 1)
            integer = int(integer_part)
            if '/' in frac_part:
                num, den = frac_part.split('/', 1)
                return cls(int(num), int(den), integer)
            else:
                return cls(0, 1, integer)

        # 普通分数格式 (如 3/5)
        elif '/' in s:
            num, den = s.split('/', 1)
            return cls(int(num), int(den))

        # 整数格式 (如 5)
        else:
            return cls(0, 1, int(s))

    def __str__(self):
        """转换为字符串表示"""
        if self.integer != 0:
            if self.numerator == 0:
                return f"{self.integer}"
            return f"{self.integer}'{self.numerator}/{self.denominator}"
        elif self.numerator == 0:
            return "0"
        else:
            return f"{self.numerator}/{self.denominator}"

    def __eq__(self, other):
        """判断两个分数是否相等"""
        if not isinstance(other, Fraction):
            return False
        self.simplify()
        other.simplify()
        return (self.integer == other.integer and
                self.numerator == other.numerator and
                self.denominator == other.denominator)

    def __add__(self, other):
        """加法运算"""
        num1, den1 = self.to_improper()
        num2, den2 = other.to_improper()
        new_num = num1 * den2 + num2 * den1
        new_den = den1 * den2
        return Fraction(new_num, new_den)

    def __sub__(self, other):
        """减法运算"""
        num1, den1 = self.to_improper()
        num2, den2 = other.to_improper()
        new_num = num1 * den2 - num2 * den1
        new_den = den1 * den2

        # 确保结果非负
        if new_num < 0:
            return None
        return Fraction(new_num, new_den)

    def __mul__(self, other):
        """乘法运算"""
        num1, den1 = self.to_improper()
        num2, den2 = other.to_improper()
        new_num = num1 * num2
        new_den = den1 * den2
        return Fraction(new_num, new_den)

    def __truediv__(self, other):
        """除法运算"""
        num1, den1 = self.to_improper()
        num2, den2 = other.to_improper()

        # 避免除以0
        if num2 == 0:
            return None

        new_num = num1 * den2
        new_den = den1 * num2
        return Fraction(new_num, new_den)


class Expression:
    """表达式类，用于生成和处理数学表达式"""

    def __init__(self, expr_str, value):
        self.expr_str = expr_str  # 表达式字符串
        self.value = value  # 表达式计算结果

    def __str__(self):
        return f"{self.expr_str} ="


def generate_number(range_limit):
    """生成指定范围内的随机数（自然数或分数）"""
    is_fraction = random.choice([True, False])

    if is_fraction and range_limit > 1:
        # 生成真分数
        denominator = random.randint(2, range_limit - 1)
        numerator = random.randint(1, denominator - 1)

        # 有一定概率生成带分数
        if random.random() < 0.3 and range_limit > 1:
            integer = random.randint(1, range_limit - 1)
            return Fraction(numerator, denominator, integer)
        return Fraction(numerator, denominator)
    else:
        # 生成自然数
        return Fraction(0, 1, random.randint(0, range_limit - 1))


def generate_expression(operator_count, range_limit):
    """生成一个表达式，确保返回有效结果"""
    if operator_count == 0:
        # 生成一个数字作为表达式
        num = generate_number(range_limit)
        return Expression(str(num), num)

    # 循环直到生成有效的表达式
    while True:
        # 随机选择运算符
        op = random.choice(['+', '-', '×', '÷'])

        # 分配运算符给左右子表达式
        left_ops = random.randint(0, operator_count - 1)
        right_ops = operator_count - 1 - left_ops

        # 生成左右子表达式（递归）
        left_expr = generate_expression(left_ops, range_limit)
        right_expr = generate_expression(right_ops, range_limit)

        # 检查子表达式是否有效
        if left_expr is None or right_expr is None:
            continue

        # 根据运算符计算结果并验证
        result = None
        if op == '+':
            result = left_expr.value + right_expr.value
        elif op == '-':
            result = left_expr.value - right_expr.value
            # 确保减法结果非负
            if result is None:
                continue
        elif op == '×':
            result = left_expr.value * right_expr.value
        elif op == '÷':
            # 确保除法结果有效
            result = left_expr.value / right_expr.value
            if result is None:
                continue

        # 随机决定是否添加括号
        add_parentheses = random.random() < 0.3
        left_str = f"({left_expr.expr_str})" if add_parentheses and left_ops > 0 else left_expr.expr_str
        add_parentheses = random.random() < 0.3
        right_str = f"({right_expr.expr_str})" if add_parentheses and right_ops > 0 else right_expr.expr_str

        # 构建表达式字符串
        expr_str = f"{left_str} {op} {right_str}"
        return Expression(expr_str, result)
def normalize_expression(expr_str):
    """标准化表达式，用于去重"""
    # 移除所有括号
    normalized = re.sub(r'\(([^()]+)\)', r'\1', expr_str)

    # 处理加法和乘法的交换律
    for op in ['+', '×']:
        if op in normalized:
            parts = normalized.split(f' {op} ')
            if len(parts) == 2:
                # 递归标准化子部分
                part1 = normalize_expression(parts[0])
                part2 = normalize_expression(parts[1])
                # 排序以处理交换律
                if part1 > part2:
                    return f"{part2} {op} {part1}"
    return normalized


def generate_unique_expressions(num, range_limit, max_ops=3):
    """生成指定数量的不重复表达式"""
    expressions = []
    seen = set()

    while len(expressions) < num:
        # 随机选择运算符数量（1到max_ops）
        op_count = random.randint(1, max_ops) if num > 0 else 0

        # 生成表达式
        expr = None
        while expr is None:
            expr = generate_expression(op_count, range_limit)

        # 检查是否重复
        normalized = normalize_expression(expr.expr_str)
        if normalized not in seen:
            seen.add(normalized)
            expressions.append(expr)

    return expressions


def save_expressions(expressions, exercises_file="Exercises.txt", answers_file="Answers.txt"):
    """保存表达式和答案到文件"""
    with open(exercises_file, "w", encoding="utf-8") as f_ex:
        with open(answers_file, "w", encoding="utf-8") as f_ans:
            for expr in expressions:
                f_ex.write(f"{expr}\n")
                f_ans.write(f"{expr.value}\n")


def parse_expression(expr_str):
    """解析表达式字符串并计算结果"""
    # 移除等号
    expr_str = expr_str.replace("=", "").strip()

    # 替换运算符为Python可识别的
    expr_str = expr_str.replace("×", "*").replace("÷", "/")

    # 替换分数格式
    def replace_fraction(match):
        if "'" in match.group():
            integer, frac = match.group().split("'")
            num, den = frac.split("/")
            return f"({integer}) + ({num})/({den})"
        elif "/" in match.group():
            num, den = match.group().split("/")
            return f"({num})/({den})"
        else:
            return match.group()

    # 查找所有数字和分数
    pattern = r"\d+'\d+/\d+|\d+/\d+|\d+"
    expr_str = re.sub(pattern, replace_fraction, expr_str)

    # 使用Python的fractions模块计算结果
    try:
        result = eval(expr_str, {"__builtins__": None}, {"Fraction": PyFraction})
        numerator = result.numerator
        denominator = result.denominator

        integer = numerator // denominator
        remainder = numerator % denominator

        return Fraction(remainder, denominator, integer)
    except:
        return None


def check_answers(exercise_file, answer_file, grade_file="Grade.txt"):
    """检查答案并生成评分结果"""
    correct = []
    wrong = []

    try:
        with open(exercise_file, "r", encoding="utf-8") as f_ex, \
                open(answer_file, "r", encoding="utf-8") as f_ans:

            for idx, (ex_line, ans_line) in enumerate(zip(f_ex, f_ans), 1):
                # 解析题目和答案
                correct_ans = parse_expression(ex_line.strip())
                user_ans = Fraction.from_string(ans_line.strip())

                if correct_ans is not None and correct_ans == user_ans:
                    correct.append(idx)
                else:
                    wrong.append(idx)

        # 写入评分结果
        with open(grade_file, "w", encoding="utf-8") as f:
            f.write(f"Correct: {len(correct)} ({', '.join(map(str, correct))})\n")
            f.write(f"Wrong: {len(wrong)} ({', '.join(map(str, wrong))})\n")

        return True

    except Exception as e:
        print(f"验证过程出错: {e}")
        return False


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(description="小学四则运算题目生成器")

    # 分组确保 mutually exclusive
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-n", type=int, help="生成题目的数量")
    group.add_argument("-e", help="题目文件路径，用于验证答案")

    parser.add_argument("-r", type=int, help="数值范围（必须与-n同时使用）")
    parser.add_argument("-a", help="答案文件路径，用于验证答案")

    args = parser.parse_args()

    # 验证参数
    if args.n is not None:
        if args.r is None:
            parser.error("-n参数必须与-r参数同时使用")
        if args.n < 1:
            parser.error("-n参数必须为正整数")
        if args.r < 1:
            parser.error("-r参数必须为正整数")

        # 生成题目
        print(f"正在生成{args.n}道题目，数值范围为{args.r}...")
        expressions = generate_unique_expressions(args.n, args.r)
        save_expressions(expressions)
        print("题目已生成到Exercises.txt，答案已生成到Answers.txt")

    elif args.e is not None:
        if args.a is None:
            parser.error("-e参数必须与-a参数同时使用")

        # 验证答案
        print(f"正在验证答案...")
        if check_answers(args.e, args.a):
            print("验证完成，结果已保存到Grade.txt")


if __name__ == "__main__":
    main()