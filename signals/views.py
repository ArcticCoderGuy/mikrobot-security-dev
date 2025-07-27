from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import MQL5Signal
from .serializers import (
    MQL5SignalSerializer, 
    MQL5SignalCreateSerializer, 
    MQL5SignalUpdateSerializer
)
from .llm_agent import analyze_signal_with_llm, LLMSignalAnalyzer
from .mcp_integration import process_signal_through_mcp, hansei_logger

class MQL5SignalViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for MQL5Signal management
    """
    
    queryset = MQL5Signal.objects.all()
    serializer_class = MQL5SignalSerializer
    permission_classes = [AllowAny]  # Changed for demo - React integration
    
    # Enable filtering and searching (disabled for Python 3.13 compatibility)
    # filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    # filterset_fields = ['status', 'direction', 'symbol', 'source_name', 'signal_strength', 'timeframe_combination']
    filter_backends = [SearchFilter, OrderingFilter]  # Only basic filters
    search_fields = ['symbol', 'source_name']
    ordering_fields = ['received_at', 'signal_timestamp', 'entry_price']
    ordering = ['-received_at']
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'create':
            return MQL5SignalCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return MQL5SignalUpdateSerializer
        return MQL5SignalSerializer
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a signal for trading"""
        signal = self.get_object()
        
        if signal.status != 'pending':
            return Response(
                {'error': 'Only pending signals can be approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        signal.status = 'approved'
        signal.save()
        
        return Response({
            'message': 'Signal approved successfully',
            'signal_id': str(signal.id),
            'status': signal.status
        })
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a signal"""
        signal = self.get_object()
        
        if signal.status != 'pending':
            return Response(
                {'error': 'Only pending signals can be rejected'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        rejection_reason = request.data.get('rejection_reason', '')
        if not rejection_reason:
            return Response(
                {'error': 'Rejection reason is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        signal.status = 'rejected'
        signal.rejection_reason = rejection_reason
        signal.save()
        
        return Response({
            'message': 'Signal rejected successfully',
            'signal_id': str(signal.id),
            'status': signal.status,
            'rejection_reason': signal.rejection_reason
        })
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """Mark signal as executed"""
        signal = self.get_object()
        
        if signal.status != 'approved':
            return Response(
                {'error': 'Only approved signals can be executed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        signal.status = 'executed'
        signal.save()
        
        return Response({
            'message': 'Signal marked as executed',
            'signal_id': str(signal.id),
            'status': signal.status
        })
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending signals"""
        pending_signals = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(pending_signals, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def approved(self, request):
        """Get all approved signals"""
        approved_signals = self.get_queryset().filter(status='approved')
        serializer = self.get_serializer(approved_signals, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get signal statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_signals': queryset.count(),
            'pending': queryset.filter(status='pending').count(),
            'approved': queryset.filter(status='approved').count(),
            'rejected': queryset.filter(status='rejected').count(),
            'executed': queryset.filter(status='executed').count(),
            'expired': queryset.filter(status='expired').count(),
            'by_source': {},
            'by_symbol': {},
            'by_direction': {
                'BUY': queryset.filter(direction='BUY').count(),
                'SELL': queryset.filter(direction='SELL').count()
            }
        }
        
        # Source statistics
        for signal in queryset.values('source_name').distinct():
            source = signal['source_name']
            stats['by_source'][source] = queryset.filter(source_name=source).count()
        
        # Symbol statistics
        for signal in queryset.values('symbol').distinct():
            symbol = signal['symbol']
            stats['by_symbol'][symbol] = queryset.filter(symbol=symbol).count()
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def valid_signals(self, request):
        """Get all valid signals (good R:R ratio)"""
        valid_signals = []
        for signal in self.get_queryset():
            if signal.is_valid_signal():
                valid_signals.append(signal)
        
        serializer = self.get_serializer(valid_signals, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_approve(self, request):
        """Bulk approve multiple signals"""
        signal_ids = request.data.get('signal_ids', [])
        
        if not signal_ids:
            return Response(
                {'error': 'signal_ids list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pending_signals = self.get_queryset().filter(
            id__in=signal_ids,
            status='pending'
        )
        
        updated_count = pending_signals.update(status='approved')
        
        return Response({
            'message': f'{updated_count} signals approved successfully',
            'approved_count': updated_count
        })
    
    @action(detail=False, methods=['post'])
    def bulk_reject(self, request):
        """Bulk reject multiple signals"""
        signal_ids = request.data.get('signal_ids', [])
        rejection_reason = request.data.get('rejection_reason', 'Bulk rejected')
        
        if not signal_ids:
            return Response(
                {'error': 'signal_ids list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pending_signals = self.get_queryset().filter(
            id__in=signal_ids,
            status='pending'
        )
        
        updated_count = pending_signals.update(
            status='rejected',
            rejection_reason=rejection_reason
        )
        
        return Response({
            'message': f'{updated_count} signals rejected successfully',
            'rejected_count': updated_count,
            'rejection_reason': rejection_reason
        })
    
    @action(detail=True, methods=['post'])
    def analyze_with_llm(self, request, pk=None):
        """Analyze signal with LLM"""
        signal = self.get_object()
        
        if signal.status != 'pending':
            return Response(
                {'error': 'Only pending signals can be analyzed with LLM'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Analyze signal with LLM
        result = analyze_signal_with_llm(str(signal.id))
        
        return Response({
            'signal_id': str(signal.id),
            'is_valid': result.is_valid,
            'confidence': result.confidence,
            'stop_loss': float(result.stop_loss) if result.stop_loss else None,
            'take_profit': float(result.take_profit) if result.take_profit else None,
            'risk_score': result.risk_score,
            'reasoning': result.reasoning,
            'error_message': result.error_message,
            'new_status': signal.status
        })
    
    @action(detail=False, methods=['post'])
    def bulk_analyze_llm(self, request):
        """Bulk analyze multiple signals with LLM"""
        signal_ids = request.data.get('signal_ids', [])
        
        if not signal_ids:
            return Response(
                {'error': 'signal_ids list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get pending signals
        pending_signals = self.get_queryset().filter(
            id__in=signal_ids,
            status='pending'
        )
        
        results = []
        analyzer = LLMSignalAnalyzer()
        
        for signal in pending_signals:
            try:
                result = analyzer.analyze_signal(signal)
                analyzer.update_signal_with_analysis(signal, result)
                
                results.append({
                    'signal_id': str(signal.id),
                    'is_valid': result.is_valid,
                    'confidence': result.confidence,
                    'error_message': result.error_message
                })
            except Exception as e:
                results.append({
                    'signal_id': str(signal.id),
                    'is_valid': False,
                    'confidence': 0.0,
                    'error_message': str(e)
                })
        
        return Response({
            'message': f'{len(results)} signals analyzed with LLM',
            'results': results
        })
    
    @action(detail=False, methods=['get'])
    def llm_stats(self, request):
        """Get LLM analysis statistics"""
        queryset = self.get_queryset()
        
        # Count signals with LLM analysis
        llm_analyzed = queryset.filter(
            raw_signal_data__has_key='llm_analysis'
        ).count()
        
        # Count by LLM decision
        llm_approved = queryset.filter(
            raw_signal_data__has_key='llm_analysis',
            status='approved'
        ).count()
        
        llm_rejected = queryset.filter(
            raw_signal_data__has_key='llm_analysis',
            status='rejected'
        ).count()
        
        # Average confidence
        llm_signals = queryset.filter(raw_signal_data__has_key='llm_analysis')
        avg_confidence = 0
        if llm_signals.exists():
            confidences = []
            for signal in llm_signals:
                llm_data = signal.raw_signal_data.get('llm_analysis', {})
                confidence = llm_data.get('confidence', 0)
                if confidence:
                    confidences.append(confidence)
            
            if confidences:
                avg_confidence = sum(confidences) / len(confidences)
        
        return Response({
            'total_signals': queryset.count(),
            'llm_analyzed': llm_analyzed,
            'llm_approved': llm_approved,
            'llm_rejected': llm_rejected,
            'llm_approval_rate': round((llm_approved / llm_analyzed * 100), 2) if llm_analyzed > 0 else 0,
            'average_confidence': round(avg_confidence, 3)
        })
    
    @action(detail=True, methods=['post'])
    def process_with_mcp(self, request, pk=None):
        """Process signal through MCP pipeline"""
        signal = self.get_object()
        
        if signal.status not in ['pending', 'approved']:
            return Response(
                {'error': 'Only pending or approved signals can be processed through MCP'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process through MCP
        success, message = process_signal_through_mcp(signal)
        
        return Response({
            'signal_id': str(signal.id),
            'mcp_processing': {
                'success': success,
                'message': message
            }
        })
    
    @action(detail=False, methods=['post'])
    def bulk_process_mcp(self, request):
        """Bulk process multiple signals through MCP"""
        signal_ids = request.data.get('signal_ids', [])
        
        if not signal_ids:
            return Response(
                {'error': 'signal_ids list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get signals
        signals = self.get_queryset().filter(
            id__in=signal_ids,
            status__in=['pending', 'approved']
        )
        
        results = []
        for signal in signals:
            try:
                success, message = process_signal_through_mcp(signal)
                results.append({
                    'signal_id': str(signal.id),
                    'success': success,
                    'message': message
                })
            except Exception as e:
                results.append({
                    'signal_id': str(signal.id),
                    'success': False,
                    'message': str(e)
                })
        
        return Response({
            'message': f'{len(results)} signals processed through MCP',
            'results': results
        })
    
    @action(detail=False, methods=['get'])
    def hansei_logs(self, request):
        """Get recent Hansei logs"""
        try:
            import json
            from django.conf import settings
            
            hansei_file = getattr(settings, 'MCP_CONFIG', {}).get('hansei_log_file', 'hansei_log.json')
            
            try:
                with open(hansei_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
                
                # Get recent logs (last 50)
                recent_logs = logs[-50:] if len(logs) > 50 else logs
                
                return Response({
                    'total_logs': len(logs),
                    'recent_logs': recent_logs
                })
            except FileNotFoundError:
                return Response({
                    'total_logs': 0,
                    'recent_logs': [],
                    'message': 'No Hansei log file found'
                })
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def timeframes(self, request):
        """Get available timeframe combinations"""
        from .models import MQL5Signal
        
        timeframes = []
        for choice_value, choice_label in MQL5Signal.TIMEFRAME_CHOICES:
            timeframes.append({
                'value': choice_value,
                'label': choice_label,
                'display': choice_value
            })
        
        return Response({
            'timeframes': timeframes,
            'default': 'H1/M15'
        })
    
    @action(detail=False, methods=['get'])
    def timeframe_stats(self, request):
        """Get statistics by timeframe combination"""
        queryset = self.get_queryset()
        
        timeframe_stats = {}
        for signal in queryset.values('timeframe_combination').distinct():
            tf = signal['timeframe_combination']
            if tf:
                timeframe_stats[tf] = {
                    'total': queryset.filter(timeframe_combination=tf).count(),
                    'pending': queryset.filter(timeframe_combination=tf, status='pending').count(),
                    'approved': queryset.filter(timeframe_combination=tf, status='approved').count(),
                    'executed': queryset.filter(timeframe_combination=tf, status='executed').count()
                }
        
        return Response({
            'timeframe_stats': timeframe_stats,
            'total_signals': queryset.count()
        })
    
    @action(detail=False, methods=['post'])
    def set_timeframe(self, request):
        """Set timeframe for multiple signals"""
        signal_ids = request.data.get('signal_ids', [])
        timeframe_combination = request.data.get('timeframe_combination')
        
        if not signal_ids:
            return Response(
                {'error': 'signal_ids list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not timeframe_combination:
            return Response(
                {'error': 'timeframe_combination is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate timeframe combination
        from .models import MQL5Signal
        valid_timeframes = [choice[0] for choice in MQL5Signal.TIMEFRAME_CHOICES]
        if timeframe_combination not in valid_timeframes:
            return Response(
                {'error': f'Invalid timeframe combination. Valid options: {valid_timeframes}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update signals
        signals = self.get_queryset().filter(id__in=signal_ids)
        updated_count = signals.update(timeframe_combination=timeframe_combination)
        
        return Response({
            'message': f'{updated_count} signals updated with timeframe {timeframe_combination}',
            'updated_count': updated_count,
            'timeframe_combination': timeframe_combination
        })
    
    @action(detail=False, methods=['post'])
    def send_timeframe_to_pure(self, request):
        """Send timeframe settings to PURE Signal Detector"""
        timeframe_combination = request.data.get('timeframe_combination')
        symbol = request.data.get('symbol', '')
        
        if not timeframe_combination:
            return Response(
                {'error': 'timeframe_combination is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate timeframe combination
        from .models import MQL5Signal
        valid_timeframes = [choice[0] for choice in MQL5Signal.TIMEFRAME_CHOICES]
        if timeframe_combination not in valid_timeframes:
            return Response(
                {'error': f'Invalid timeframe combination. Valid options: {valid_timeframes}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse timeframe combination
        if '/' in timeframe_combination:
            higher_tf, lower_tf = timeframe_combination.split('/')
        else:
            return Response(
                {'error': 'Invalid timeframe format. Expected format: H1/M15'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Prepare command for PURE EA
        pure_command = {
            'action': 'SET_TIMEFRAMES',
            'higher_timeframe': higher_tf,
            'lower_timeframe': lower_tf,
            'symbol': symbol or 'ALL',
            'timestamp': request.data.get('timestamp', ''),
            'source': 'Django Admin'
        }
        
        try:
            # You would typically send this to PURE EA via:
            # 1. File write to a command file that EA reads
            # 2. HTTP request to EA's webhook
            # 3. Database table that EA monitors
            # 4. TCP socket communication
            
            # For now, we'll log it for the user to implement
            import json
            import os
            from django.utils import timezone
            
            # Write command to a file that PURE EA can read
            command_file = os.path.join('pure_commands', f'timeframe_command_{timezone.now().strftime("%Y%m%d_%H%M%S")}.json')
            os.makedirs(os.path.dirname(command_file), exist_ok=True)
            
            with open(command_file, 'w') as f:
                json.dump(pure_command, f, indent=2)
            
            return Response({
                'message': f'Timeframe command sent to PURE EA: {timeframe_combination}',
                'command': pure_command,
                'command_file': command_file,
                'instructions': 'PURE Signal Detector should read this command file and update its timeframe settings'
            })
            
        except Exception as e:
            return Response(
                {'error': f'Failed to send command to PURE EA: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
