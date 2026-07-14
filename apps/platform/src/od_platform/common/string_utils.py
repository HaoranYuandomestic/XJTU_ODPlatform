#!/usr/bin/env python
"""字符串工具——CJK 感知的对齐 / 表格格式化。"""


def get_display_width(text: str) -> int:
    """计算字符串的终端显示宽度。"""
    return sum(2 if _is_wide_char(char) else 1 for char in text)


def _is_wide_char(char: str) -> bool:
    """判断单字符是否占两个显示宽度。"""
    return (
        "\u4e00" <= char <= "\u9fff"
        or "\u3000" <= char <= "\u303f"
        or "\uff00" <= char <= "\uffef"
        or "\u3400" <= char <= "\u4dbf"
        or "\u3040" <= char <= "\u309f"
        or "\u30a0" <= char <= "\u30ff"
        or "\uac00" <= char <= "\ud7af"
    )


def pad_to_width(text: str, width: int, align: str = "left") -> str:
    """将字符串填充到目标显示宽度。"""
    padding = width - get_display_width(text)
    if padding <= 0:
        return text
    if align == "right":
        return " " * padding + text
    if align == "center":
        left = padding // 2
        return " " * left + text + " " * (padding - left)
    return text + " " * padding


def format_table_row(columns: list, widths: list, aligns: list | None = None) -> str:
    """格式化 CJK 感知的表格行。"""
    if aligns is None:
        aligns = ["left"] * len(columns)
    if not len(columns) == len(widths) == len(aligns):
        raise ValueError("列数 / 宽度 / 对齐数必须一致")
    return " ".join(
        pad_to_width(str(col), width, align)
        for col, width, align in zip(columns, widths, aligns, strict=True)
    )


def format_table_separator(widths: list, char: str = "-") -> str:
    """生成与表格列宽匹配的分隔线。"""
    return char * (sum(widths) + len(widths) - 1)


if __name__ == "__main__":
    widths = [12, 20, 6]
    aligns = ["left", "left", "right"]
    print(format_table_row(["ID", "类别名称", "数量"], widths, aligns))
    print(format_table_separator(widths))
    print(format_table_row(["2", "反光衣", "116"], widths, aligns))
