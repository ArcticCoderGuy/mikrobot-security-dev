from rest_framework import serializers
from .models import MQL5Signal

class MQL5SignalSerializer(serializers.ModelSerializer):
    """
    Serializer for MQL5Signal model
    """
    
    risk_reward_ratio = serializers.SerializerMethodField()
    is_valid = serializers.SerializerMethodField()
    
    class Meta:
        model = MQL5Signal
        fields = [
            'id',
            'source_name',
            'symbol',
            'direction',
            'entry_price',
            'stop_loss',
            'take_profit',
            'signal_strength',
            'received_at',
            'signal_timestamp',
            'status',
            'rejection_reason',
            'raw_signal_data',
            'risk_reward_ratio',
            'is_valid'
        ]
        read_only_fields = ['id', 'received_at', 'risk_reward_ratio', 'is_valid']
    
    def get_risk_reward_ratio(self, obj):
        """Calculate risk:reward ratio"""
        return obj.calculate_risk_reward_ratio()
    
    def get_is_valid(self, obj):
        """Check if signal is valid"""
        return obj.is_valid_signal()
    
    def validate(self, data):
        """Custom validation"""
        # Validate price levels make sense
        entry = float(data.get('entry_price', 0))
        stop_loss = float(data.get('stop_loss', 0))
        take_profit = float(data.get('take_profit', 0))
        direction = data.get('direction')
        
        if direction == 'BUY':
            if stop_loss >= entry:
                raise serializers.ValidationError("Stop loss must be below entry price for BUY signals")
            if take_profit <= entry:
                raise serializers.ValidationError("Take profit must be above entry price for BUY signals")
        elif direction == 'SELL':
            if stop_loss <= entry:
                raise serializers.ValidationError("Stop loss must be above entry price for SELL signals")
            if take_profit >= entry:
                raise serializers.ValidationError("Take profit must be below entry price for SELL signals")
        
        return data


class MQL5SignalCreateSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for creating new signals
    """
    
    class Meta:
        model = MQL5Signal
        fields = [
            'source_name',
            'symbol',
            'direction',
            'entry_price',
            'stop_loss',
            'take_profit',
            'signal_strength',
            'signal_timestamp',
            'raw_signal_data'
        ]
    
    def create(self, validated_data):
        """Create new signal with pending status"""
        validated_data['status'] = 'pending'
        return super().create(validated_data)


class MQL5SignalUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating signal status
    """
    
    class Meta:
        model = MQL5Signal
        fields = ['status', 'rejection_reason']
    
    def validate_status(self, value):
        """Validate status transitions"""
        if self.instance:
            current_status = self.instance.status
            
            # Define allowed transitions
            allowed_transitions = {
                'pending': ['approved', 'rejected'],
                'approved': ['executed', 'expired'],
                'rejected': ['pending'],  # Allow reprocessing
                'executed': [],  # Final state
                'expired': []   # Final state
            }
            
            if value not in allowed_transitions.get(current_status, []):
                raise serializers.ValidationError(
                    f"Cannot transition from {current_status} to {value}"
                )
        
        return value
    
    def validate(self, data):
        """Require rejection reason when rejecting"""
        if data.get('status') == 'rejected' and not data.get('rejection_reason'):
            raise serializers.ValidationError(
                "Rejection reason is required when rejecting a signal"
            )
        return data