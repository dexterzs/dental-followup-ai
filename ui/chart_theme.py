"""
Plotly 医疗 SaaS 统一图表主题

用法：
    from ui.chart_theme import apply_theme, COLORS
    fig = go.Figure(...)
    fig = apply_theme(fig)
    st.plotly_chart(fig)
"""
import plotly.graph_objects as go
import plotly.io as pio

# ============================================================
# 调色板
# ============================================================

COLORS = {
    # 主色系
    "primary":     "#2b6cb0",
    "primary_soft":"rgba(43,108,176,0.10)",
    "primary_mid": "rgba(43,108,176,0.60)",

    # 风险色（医疗专用）
    "risk_high":   "#c72a2a",
    "risk_mid":    "#b86e00",
    "risk_low":    "#2b7a3e",

    # 语义色
    "success":     "#2b7a3e",
    "warning":     "#b86e00",
    "danger":      "#c72a2a",
    "info":        "#2b6cb0",

    # 图表系列色（低饱和，适合多系列）
    "series": [
        "#2b6cb0",  # 蓝
        "#5b9bd5",  # 浅蓝
        "#2b7a3e",  # 绿
        "#b86e00",  # 琥珀
        "#c72a2a",  # 红
        "#8c8c8c",  # 灰
        "#6b6b6b",  # 深灰
    ],

    # 网格/背景
    "grid":        "#f0f0f0",
    "bg":          "rgba(0,0,0,0)",
    "plot_bg":     "rgba(0,0,0,0)",
    "zero_line":   "#e8e8e8",
}

# ============================================================
# 字体
# ============================================================
FONT_FAMILY = "PingFang SC, Microsoft YaHei, Helvetica Neue, sans-serif"

FONT = {
    "title":   dict(family=FONT_FAMILY, size=15, color="#262626"),
    "axis":    dict(family=FONT_FAMILY, size=11, color="#6b6b6b"),
    "tick":    dict(family=FONT_FAMILY, size=10, color="#8c8c8c"),
    "legend":  dict(family=FONT_FAMILY, size=11, color="#6b6b6b"),
    "tooltip": dict(family=FONT_FAMILY, size=12, color="#262626"),
}

# ============================================================
# 通用布局模板
# ============================================================
BASE_LAYOUT = dict(
    font=dict(family=FONT_FAMILY, color="#262626"),
    paper_bgcolor=COLORS["bg"],
    plot_bgcolor=COLORS["plot_bg"],
    margin=dict(t=10, b=10, l=10, r=10),

    # 坐标轴
    xaxis=dict(
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["zero_line"],
        linecolor=COLORS["grid"],
        title_font=FONT["axis"],
        tickfont=FONT["tick"],
    ),
    yaxis=dict(
        gridcolor=COLORS["grid"],
        zerolinecolor=COLORS["zero_line"],
        linecolor=COLORS["grid"],
        title_font=FONT["axis"],
        tickfont=FONT["tick"],
    ),

    # 图例
    legend=dict(
        font=FONT["legend"],
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor=COLORS["grid"],
        borderwidth=1,
    ),

    # 悬停
    hovermode="closest",
    hoverlabel=dict(
        font=FONT["tooltip"],
        bgcolor="#ffffff",
        bordercolor=COLORS["grid"],
    ),
)


def apply_theme(fig):
    """
    给任意 Plotly figure 应用医疗主题。
    返回同一个 fig 对象（链式调用友好）。
    """
    fig.update_layout(**BASE_LAYOUT)
    return fig


# ============================================================
# 快捷创建（预设模板）
# ============================================================

def new_line_chart(x, y, name="", color=None):
    """创建已应用主题的折线图 trace"""
    c = color or COLORS["primary"]
    return go.Scatter(
        x=x, y=y, mode="lines+markers", name=name,
        line=dict(color=c, width=2),
        marker=dict(size=4, color=c),
        fill="tozeroy",
        fillcolor=c.replace(")", ",0.06)").replace("rgb", "rgba"),
        hovertemplate="%{x}<br>%{y} 次<extra></extra>",
    )


def new_pie(labels, values, hole=0.5):
    """创建已应用主题的环形饼图 trace"""
    palette = COLORS["series"][:len(labels)]
    return go.Pie(
        labels=labels, values=values, hole=hole,
        marker=dict(colors=palette, line=dict(color="#fff", width=1)),
        textfont=dict(family=FONT_FAMILY, size=12, color="#262626"),
        textinfo="label+percent",
    )


def new_radar(values, categories, color=None):
    """创建已应用主题的雷达图 trace"""
    c = color or COLORS["primary"]
    return go.Scatterpolar(
        r=values, theta=categories, fill="toself",
        marker=dict(color=c),
        fillcolor=c.replace(")", ",0.10)").replace("rgb", "rgba") if "rgb" in c else "rgba(43,108,176,0.10)",
        line=dict(color=c, width=2),
        hovertemplate="%{theta}: %{r}/100<extra></extra>",
    )
