from django.contrib import admin
from .models import PolymerData

# Register your models here.

@admin.register(PolymerData)
class PolymerDataAdmin(admin.ModelAdmin):
    list_display = ['polymer_name', 'abbreviation', 'polymer_class', 'polymer_type', 'polymer_thermal_type', 'polymer_homo_block', 'polymer_chain_structure', 'properties', 'value', 'created_at']
    list_filter = ['polymer_class', 'polymer_type', 'polymer_thermal_type', 'polymer_homo_block', 'polymer_chain_structure', 'properties', 'force_field', 'created_at']
    search_fields = ['polymer_name', 'abbreviation', 'source_monomer', 'title', 'doi', 'force_field']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('polymer_name', 'abbreviation', 'source_monomer', 'polymer_class', 'force_field')
        }),
        ('Polymer Classification', {
            'fields': ('polymer_type', 'polymer_thermal_type', 'polymer_homo_block', 'polymer_chain_structure')
        }),
        ('Trade Names', {
            'fields': ('common_trade_names',)
        }),
        ('Research Information', {
            'fields': ('title', 'abstract', 'doi')
        }),
        ('Property Data', {
            'fields': ('properties', 'value')
        }),
        ('Additional Information', {
            'fields': ('extra_info',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_common_trade_names_display(self, obj):
        return ', '.join(obj.common_trade_names) if obj.common_trade_names else 'None'
    get_common_trade_names_display.short_description = 'Trade Names'
