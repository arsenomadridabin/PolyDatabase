from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.db.models import Q, Count, Max, Subquery, OuterRef
from .models import PolymerData

# Create your views here.

class PolymerListView(ListView):
    model = PolymerData
    template_name = 'polymer_database/polymer_list.html'
    context_object_name = 'polymers'
    paginate_by = 20
    
    def get_queryset(self):
        # Only show results if there's a search query or filter
        search_query = self.request.GET.get('search')
        polymer_type_filter = self.request.GET.get('polymer_type')
        polymer_thermal_type_filter = self.request.GET.get('polymer_thermal_type')
        polymer_homo_block_filter = self.request.GET.get('polymer_homo_block')
        polymer_chain_structure_filter = self.request.GET.get('polymer_chain_structure')
        
        # If no search parameters, return empty queryset
        if not any([search_query, polymer_type_filter, polymer_thermal_type_filter, 
                    polymer_homo_block_filter, polymer_chain_structure_filter]):
            return PolymerData.objects.none()
        
        queryset = PolymerData.objects.all()
        
        # Search functionality
        if search_query:
            # Normalize the search query for DOI matching (remove common DOI prefixes)
            search_normalized = search_query.strip().lower()
            if search_normalized.startswith('https://doi.org/'):
                search_normalized = search_normalized.replace('https://doi.org/', '')
            elif search_normalized.startswith('http://doi.org/'):
                search_normalized = search_normalized.replace('http://doi.org/', '')
            
            # Create Q objects for DOI matching with multiple formats
            doi_filter = (
                Q(doi__icontains=search_query) |
                Q(doi__icontains=search_normalized) |
                Q(doi__icontains=f"https://doi.org/{search_normalized}") |
                Q(doi__icontains=f"http://doi.org/{search_normalized}")
            )
            
            queryset = queryset.filter(
                Q(polymer_name__icontains=search_query) |
                Q(abbreviation__icontains=search_query) |
                Q(source_monomer__icontains=search_query) |
                Q(title__icontains=search_query) |
                doi_filter
            )
        
        # Filter by polymer type
        if polymer_type_filter:
            queryset = queryset.filter(polymer_type=polymer_type_filter)
        
        # Filter by polymer thermal type
        if polymer_thermal_type_filter:
            queryset = queryset.filter(polymer_thermal_type=polymer_thermal_type_filter)
        
        # Filter by polymer homo/block
        if polymer_homo_block_filter:
            queryset = queryset.filter(polymer_homo_block=polymer_homo_block_filter)
        
        # Filter by polymer chain structure
        if polymer_chain_structure_filter:
            queryset = queryset.filter(polymer_chain_structure=polymer_chain_structure_filter)
        
        # Group by DOI only and get a representative title
        # Use a subquery to get the first non-empty title for each DOI
        from django.db.models import Subquery, Case, When, CharField, F, IntegerField
        
        # Get the first non-empty title for each DOI using a subquery
        # Use the filtered queryset to ensure we're getting titles from the filtered data
        non_empty_title_subquery = queryset.filter(
            doi=OuterRef('doi')
        ).exclude(
            Q(title__isnull=True) | Q(title='')
        ).values('title')[:1]
        
        # Count ALL polymers for each DOI (not just filtered ones)
        # Use a subquery to get total count of polymers for this DOI from the base model
        total_polymer_count_subquery = PolymerData.objects.filter(
            doi=OuterRef('doi')
        ).values('doi').annotate(total=Count('id')).values('total')[:1]
        
        # Group by DOI and annotate with polymer count and preferred title
        grouped = queryset.values('doi').annotate(
            # Count total polymers for this DOI (all polymers, not just filtered)
            polymer_count=Subquery(
                total_polymer_count_subquery,
                output_field=IntegerField()
            ),
            # Get first non-empty title via subquery (might be None)
            title_subquery=Subquery(
                non_empty_title_subquery,
                output_field=CharField()
            ),
            # Also get Max title as fallback
            title_max=Max('title')
        ).order_by('doi')
        
        # Use Case/When to prefer non-empty title from subquery, fallback to Max
        grouped = grouped.annotate(
            title=Case(
                When(title_subquery__isnull=False, then=F('title_subquery')),
                default=F('title_max'),
                output_field=CharField()
            )
        )
        
        # Filter out entries where title is still None or empty after all processing
        grouped = grouped.exclude(
            Q(title__isnull=True) | Q(title='')
        )
        
        return grouped
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['polymer_type_choices'] = PolymerData.POLYMER_TYPE_CHOICES
        context['polymer_thermal_type_choices'] = PolymerData.POLYMER_THERMAL_TYPE_CHOICES
        context['polymer_homo_block_choices'] = PolymerData.POLYMER_HOMO_BLOCK_CHOICES
        context['polymer_chain_structure_choices'] = PolymerData.POLYMER_CHAIN_STRUCTURE_CHOICES
        context['current_search'] = self.request.GET.get('search', '')
        context['current_polymer_type'] = self.request.GET.get('polymer_type', '')
        context['current_polymer_thermal_type'] = self.request.GET.get('polymer_thermal_type', '')
        context['current_polymer_homo_block'] = self.request.GET.get('polymer_homo_block', '')
        context['current_polymer_chain_structure'] = self.request.GET.get('polymer_chain_structure', '')
        return context

class PolymerDetailView(DetailView):
    model = PolymerData
    template_name = 'polymer_database/polymer_detail.html'
    context_object_name = 'polymer'

class PolymerByDOIView(ListView):
    model = PolymerData
    template_name = 'polymer_database/polymer_by_doi.html'
    context_object_name = 'polymers'
    paginate_by = 20
    
    def get_queryset(self):
        doi = self.kwargs.get('doi')
        if doi:
            # Handle DOIs with or without https://doi.org/ prefix
            # Build Q objects to match multiple formats
            doi_filters = Q(doi=doi)
            
            # If DOI has prefix, also try without prefix
            if doi.startswith('https://doi.org/'):
                doi_without_prefix = doi.replace('https://doi.org/', '')
                doi_filters |= Q(doi=doi_without_prefix)
            elif doi.startswith('http://doi.org/'):
                doi_without_prefix = doi.replace('http://doi.org/', '')
                doi_filters |= Q(doi=doi_without_prefix)
            else:
                # If DOI doesn't have prefix, also try with prefix
                doi_filters |= Q(doi=f"https://doi.org/{doi}")
                doi_filters |= Q(doi=f"http://doi.org/{doi}")
            
            return PolymerData.objects.filter(doi_filters).order_by('polymer_name')
        return PolymerData.objects.none()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        doi = self.kwargs.get('doi')
        if doi:
            context['doi'] = doi
            context['title'] = PolymerData.objects.filter(doi=doi).first().title if PolymerData.objects.filter(doi=doi).exists() else ''
        return context
