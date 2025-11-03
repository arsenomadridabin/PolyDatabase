from django.db import models
import json

# Create your models here.

class PolymerData(models.Model):
    # Choice fields
    POLYMER_CLASS_CHOICES = [
        ('acetal_resin', 'Acetal resin'),
        ('aramid_polyamide', 'Aramid (Polyamide)'),
        ('block_copolymer', 'Block Copolymer'),
        ('composite', 'Composite'),
        ('conjugated_polymer', 'Conjugated Polymer'),
        ('copolymer', 'Copolymer'),
        ('elastomer', 'Elastomer'),
        ('fluoropolymer', 'Fluoropolymer'),
        ('hydrogel', 'Hydrogel'),
        ('polyacrylamide', 'Polyacrylamide'),
        ('polyacrylate', 'Polyacrylate'),
        ('polyacrylonitrile', 'Polyacrylonitrile'),
        ('polyamine', 'Polyamine'),
        ('polyarylsulfone', 'Polyarylsulfone'),
        ('polycarbonate', 'Polycarbonate'),
        ('polyether', 'Polyether'),
        ('polyester', 'Polyester'),
        ('polyester_block_copolymer', 'Polyester block copolymer'),
        ('polyimide', 'Polyimide'),
        ('polymer', 'Polymer'),
        ('polymer_blend', 'Polymer Blend'),
        ('polymer_electrolyte', 'Polymer Electrolyte'),
        ('polymer_intrinsic_microporosity', 'Polymer of Intrinsic Microporosity'),
        ('polymer_inorganic_hybrid', 'Polymer-Inorganic Hybrid'),
        ('polyolefin', 'Polyolefin'),
        ('polysaccharide', 'Polysaccharide'),
        ('polyurethane', 'Polyurethane'),
        ('polyvinyl', 'Polyvinyl'),
        ('silicone', 'Silicone'),
        ('thermoset', 'Thermoset'),
        ('thermoplastic', 'Thermoplastic'),
        ('thermoplastic_thermoset', 'Thermoplastic/Thermoset'),
        ('unknown', 'Unknown'),
    ]
    
    PROPERTY_CHOICES = [
        ('density', 'Density (gm/cm³)'),
        ('radius_gyration', 'Radius of Gyration (nm)'),
        ('glass_transition_temp', 'Glass Transition Temperature (K)'),
        ('youngs_modulus', 'Youngs Modulus (GPa)'),
        ('diffusion_coefficient', 'Diffusion Coefficient (m²/s)'),
        ('viscosity', 'Viscosity (Pa s)'),
    ]
    
    POLYMER_TYPE_CHOICES = [
        ('synthetic', 'Synthetic Polymer'),
        ('semi_synthetic', 'Semi Synthetic Polymer'),
        ('natural', 'Natural Polymer'),
        ('blend', 'Natural / Synthetic Blend'),
        ('unknown', 'Unknown'),
    ]
    
    POLYMER_THERMAL_TYPE_CHOICES = [
        ('thermoplastic', 'Thermoplastic Polymer'),
        ('elastomer', 'Elastomer'),
        ('thermoset', 'Thermoset'),
        ('unknown', 'Unknown'),
    ]
    
    POLYMER_HOMO_BLOCK_CHOICES = [
        ('homopolymer', 'Homopolymer'),
        ('block_copolymer', 'Block Copolymer'),
        ('copolymer', 'Copolymer'),
        ('random_copolymer', 'Random Copolymer'),
        ('homopolymer_blend', 'Homopolymer Blend'),
        ('unknown', 'Unknown'),
    ]
    
    POLYMER_CHAIN_STRUCTURE_CHOICES = [
        ('linear', 'Linear'),
        ('crosslinked', 'Crosslinked'),
        ('network', 'Network'),
        ('branched', 'Branched'),
        ('grafted', 'Grafted'),
        ('unknown', 'Unknown'),
    ]
    
    # Basic fields
    abbreviation = models.CharField(max_length=20, help_text="Polymer abbreviation")
    polymer_name = models.CharField(max_length=200, help_text="Full name of the polymer")
    source_monomer = models.CharField(max_length=200, help_text="Source monomer used")
    common_trade_names = models.JSONField(default=list, help_text="List of common trade names")
    polymer_class = models.CharField(max_length=50, choices=POLYMER_CLASS_CHOICES, help_text="Classification of polymer")
    polymer_type = models.CharField(max_length=50, choices=POLYMER_TYPE_CHOICES, default='unknown', help_text="Type of polymer (Synthetic/Semi Synthetic/Natural)")
    polymer_thermal_type = models.CharField(max_length=50, choices=POLYMER_THERMAL_TYPE_CHOICES, default='unknown', help_text="Thermal type of polymer")
    polymer_homo_block = models.CharField(max_length=50, choices=POLYMER_HOMO_BLOCK_CHOICES, default='unknown', help_text="Homo or Block Copolymer")
    polymer_chain_structure = models.CharField(max_length=50, choices=POLYMER_CHAIN_STRUCTURE_CHOICES, default='unknown', help_text="Chain structure of polymer")
    force_field = models.CharField(max_length=100, blank=True, help_text="Force field used in simulation")
    extra_info = models.JSONField(default=dict, help_text="Additional information in JSON format")
    doi = models.CharField(max_length=200, help_text="Digital Object Identifier")
    title = models.CharField(max_length=200, help_text="Title of the research paper")
    abstract = models.TextField(help_text="Abstract of the research paper")
    properties = models.CharField(max_length=30, choices=PROPERTY_CHOICES, help_text="Type of property measured")
    value = models.CharField(max_length=50, help_text="Value of the property")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Polymer Data"
        verbose_name_plural = "Polymer Data"
        ordering = ['polymer_name']
    
    def __str__(self):
        return f"{self.polymer_name} ({self.abbreviation})"
    
    def get_common_trade_names_display(self):
        """Return formatted common trade names"""
        if isinstance(self.common_trade_names, list):
            return ', '.join(self.common_trade_names)
        return str(self.common_trade_names)
    
    def get_extra_info_display(self):
        """Return formatted extra info"""
        if isinstance(self.extra_info, dict):
            return json.dumps(self.extra_info, indent=2)
        return str(self.extra_info)
