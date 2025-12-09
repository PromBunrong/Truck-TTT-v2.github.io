# utils/charts.py
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Optional, List

def create_metric_card_chart(value: float, title: str, target: Optional[float] = None, 
                             color: str = "#3b82f6", height: int = 200):
    """Create a simple metric visualization"""
    fig = go.Figure()
    
    fig.add_trace(go.Indicator(
        mode="number+delta" if target else "number",
        value=value,
        title={"text": title, "font": {"size": 16}},
        delta={'reference': target} if target else None,
        number={"font": {"size": 36, "color": color}}
    ))
    
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig

def create_trend_line_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                            title: str, color: str = "#3b82f6", 
                            show_markers: bool = True):
    """Create line chart for trends"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df[x_col],
        y=df[y_col],
        mode='lines+markers' if show_markers else 'lines',
        line=dict(color=color, width=3),
        marker=dict(size=8, color=color),
        fill='tozeroy',
        fillcolor=f'rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.1)'
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col,
        yaxis_title=y_col,
        hovermode='x unified',
        template='plotly_white',
        height=350,
        margin=dict(l=50, r=20, t=50, b=50)
    )
    
    return fig

def create_bar_comparison_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                                color_col: Optional[str] = None, title: str = ""):
    """Create bar chart for comparisons"""
    if color_col and color_col in df.columns:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col, 
                     title=title, barmode='group',
                     color_discrete_sequence=px.colors.qualitative.Set2)
    else:
        fig = px.bar(df, x=x_col, y=y_col, title=title,
                     color_discrete_sequence=['#3b82f6'])
    
    fig.update_layout(
        template='plotly_white',
        height=350,
        margin=dict(l=50, r=20, t=50, b=50),
        xaxis_tickangle=-45
    )
    
    return fig

def create_pie_chart(values: List[float], labels: List[str], title: str = ""):
    """Create pie chart for distribution"""
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker=dict(colors=px.colors.qualitative.Set2)
    )])
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=350,
        margin=dict(l=20, r=20, t=50, b=20),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    
    return fig

def create_heatmap(df: pd.DataFrame, x_col: str, y_col: str, z_col: str, title: str = ""):
    """Create heatmap for time-based analysis"""
    pivot = df.pivot_table(values=z_col, index=y_col, columns=x_col, aggfunc='mean')
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='RdYlGn_r',
        text=pivot.values,
        texttemplate='%{text:.1f}',
        textfont={"size": 10},
        colorbar=dict(title=z_col)
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=400,
        margin=dict(l=100, r=20, t=50, b=50),
        xaxis_title=x_col,
        yaxis_title=y_col
    )
    
    return fig

def create_gauge_chart(value: float, max_value: float = 100, title: str = "",
                       thresholds: Optional[dict] = None):
    """Create gauge chart for progress/completion"""
    if thresholds is None:
        thresholds = {'low': 50, 'medium': 80, 'high': 100}
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 16}},
        delta={'reference': max_value, 'suffix': '%'},
        number={'suffix': '%', 'font': {'size': 24}},
        gauge={
            'axis': {'range': [None, max_value], 'tickwidth': 1},
            'bar': {'color': "#10b981"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, thresholds['low']], 'color': '#fee2e2'},
                {'range': [thresholds['low'], thresholds['medium']], 'color': '#fef3c7'},
                {'range': [thresholds['medium'], thresholds['high']], 'color': '#d1fae5'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': thresholds['medium']
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig

def create_timeline_chart(df: pd.DataFrame, truck_col: str, start_col: str, 
                         end_col: str, status_col: str):
    """Create Gantt-style timeline chart"""
    fig = px.timeline(df, x_start=start_col, x_end=end_col, y=truck_col, 
                      color=status_col, 
                      color_discrete_map={
                          'Waiting': '#ef4444',
                          'Loading': '#3b82f6',
                          'Completed': '#10b981'
                      })
    
    fig.update_layout(
        title="Truck Timeline",
        xaxis_title="Time",
        yaxis_title="Truck",
        template='plotly_white',
        height=400,
        margin=dict(l=100, r=20, t=50, b=50)
    )
    
    return fig

def create_scatter_plot(df: pd.DataFrame, x_col: str, y_col: str, 
                       color_col: Optional[str] = None, size_col: Optional[str] = None,
                       title: str = ""):
    """Create scatter plot for correlation analysis"""
    fig = px.scatter(df, x=x_col, y=y_col, color=color_col, size=size_col,
                     title=title, trendline="ols",
                     color_discrete_sequence=px.colors.qualitative.Set2)
    
    fig.update_layout(
        template='plotly_white',
        height=400,
        margin=dict(l=50, r=20, t=50, b=50)
    )
    
    return fig

def create_histogram_with_stats(df: pd.DataFrame, col: str, bins: int = 30, 
                                title: str = "", color: str = "#3b82f6"):
    """Create histogram with statistical annotations"""
    mean_val = df[col].mean()
    median_val = df[col].median()
    
    fig = go.Figure()
    
    fig.add_trace(go.Histogram(
        x=df[col],
        nbinsx=bins,
        marker_color=color,
        opacity=0.7,
        name='Distribution'
    ))
    
    fig.add_vline(x=mean_val, line_dash="dash", line_color="red", 
                  annotation_text=f"Mean: {mean_val:.1f}", 
                  annotation_position="top right")
    
    fig.add_vline(x=median_val, line_dash="dash", line_color="green",
                  annotation_text=f"Median: {median_val:.1f}",
                  annotation_position="top left")
    
    fig.update_layout(
        title=title,
        xaxis_title=col,
        yaxis_title="Frequency",
        template='plotly_white',
        height=350,
        margin=dict(l=50, r=20, t=50, b=50),
        showlegend=False
    )
    
    return fig

def create_multi_line_chart(df: pd.DataFrame, x_col: str, y_cols: List[str], 
                           title: str = "", labels: Optional[dict] = None):
    """Create multi-line chart for comparing multiple metrics"""
    fig = go.Figure()
    
    colors = ['#3b82f6', '#10b981', '#ef4444', '#f59e0b', '#8b5cf6']
    
    for idx, y_col in enumerate(y_cols):
        label = labels.get(y_col, y_col) if labels else y_col
        fig.add_trace(go.Scatter(
            x=df[x_col],
            y=df[y_col],
            mode='lines+markers',
            name=label,
            line=dict(color=colors[idx % len(colors)], width=2),
            marker=dict(size=6)
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col,
        yaxis_title="Value",
        template='plotly_white',
        height=400,
        margin=dict(l=50, r=20, t=50, b=50),
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    
    return fig
