from django.contrib import admin
from django.utils.html import format_html
from .models import MQL5Signal

@admin.register(MQL5Signal)
class MQL5SignalAdmin(admin.ModelAdmin):
    """
    Beautiful admin interface for MQL5 signals
    """
    
    # List view customization
    list_display = [
        'signal_summary',
        'status_badge', 
        'direction',
        'timeframe_display',
        'risk_reward_display',
        'received_at',
    ]
    
    list_filter = [
        'status',
        'direction', 
        'symbol',
        'source_name',
        'timeframe_combination',
        'received_at'
    ]
    
    search_fields = [
        'source_name',
        'symbol', 
    ]
    
    readonly_fields = [
        'id',
        'received_at',
        'risk_reward_ratio_display',
        'llm_analysis_display'
    ]
    
    # Form organization
    fieldsets = (
        ('Signal Information', {
            'fields': ('id', 'source_name')
        }),
        ('Trading Details', {
            'fields': (
                'symbol', 
                'direction', 
                'entry_price',
                'stop_loss',
                'take_profit',
                'timeframe_combination'
            )
        }),
        ('Signal Metadata', {
            'fields': (
                'signal_strength',
                'signal_timestamp',
                'risk_reward_ratio_display',
                'llm_analysis_display'
            )
        }),
        ('Processing Status', {
            'fields': (
                'status',
                'rejection_reason'
            )
        }),
        ('Raw Data', {
            'fields': ('raw_signal_data',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('received_at',),
            'classes': ('collapse',)
        })
    )
    
    # Custom methods for display
    def signal_summary(self, obj):
        return f"{obj.source_name}: {obj.symbol}"
    signal_summary.short_description = "Signal"
    
    def status_badge(self, obj):
        colors = {
            'pending': '#ffc107',    # yellow
            'approved': '#28a745',   # green  
            'rejected': '#dc3545',   # red
            'executed': '#007bff',   # blue
            'expired': '#6c757d'     # gray
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">{}</span>',
            color, 
            obj.get_status_display()
        )
    status_badge.short_description = "Status"
    
    def risk_reward_display(self, obj):
        rr = obj.calculate_risk_reward_ratio()
        if rr:
            color = '#28a745' if rr >= 2.0 else '#ffc107' if rr >= 1.5 else '#dc3545'
            return format_html(
                '<span style="color: {}; font-weight: bold;">1:{}</span>',
                color, rr
            )
        return '-'
    risk_reward_display.short_description = "R:R Ratio"
    
    def risk_reward_ratio_display(self, obj):
        return obj.calculate_risk_reward_ratio()
    risk_reward_ratio_display.short_description = "Risk:Reward Ratio"
    
    # List actions
    actions = ['approve_signals', 'reject_signals']
    
    def approve_signals(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f'{updated} signals approved.')
    approve_signals.short_description = "Approve selected signals"
    
    def reject_signals(self, request, queryset):
        updated = queryset.update(status='rejected', rejection_reason='Bulk rejected via admin')
        self.message_user(request, f'{updated} signals rejected.')
    reject_signals.short_description = "Reject selected signals"
    
    def timeframe_display(self, obj):
        """Display timeframe combination with styling"""
        timeframe = obj.get_timeframe_display()
        
        # Color coding for different timeframe combinations
        color_map = {
            'D1/H4': '#6f42c1',   # Purple - Position Trading
            'H4/H1': '#17a2b8',   # Info - Daily Swing
            'H1/M15': '#28a745',  # Success - Intraday
            'M15/M5': '#ffc107',  # Warning - Short Term
            'M15/M3': '#fd7e14',  # Orange - Micro Scalping
            'M5/M1': '#dc3545'    # Danger - Ultra Fast
        }
        
        color = color_map.get(timeframe, '#6c757d')
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            color, 
            timeframe
        )
    timeframe_display.short_description = "Timeframe"
    
    def llm_analysis_display(self, obj):
        """Display LLM analysis information"""
        if not obj.raw_signal_data or 'llm_analysis' not in obj.raw_signal_data:
            return format_html('<span style="color: #888;">No LLM analysis</span>')
        
        llm_data = obj.raw_signal_data['llm_analysis']
        confidence = llm_data.get('confidence', 0)
        reasoning = llm_data.get('reasoning', '')
        
        # Color based on confidence
        if confidence >= 0.8:
            color = '#28a745'  # Green
        elif confidence >= 0.6:
            color = '#ffc107'  # Yellow
        else:
            color = '#dc3545'  # Red
        
        return format_html(
            '<div style="font-size: 12px;">'
            '<strong style="color: {};">Confidence: {:.1%}</strong><br>'
            '<span style="color: #666;">{}</span>'
            '</div>',
            color,
            confidence,
            reasoning[:100] + '...' if len(reasoning) > 100 else reasoning
        )
    llm_analysis_display.short_description = "LLM Analysis"