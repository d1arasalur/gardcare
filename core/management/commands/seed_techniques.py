from django.core.management.base import BaseCommand
from core.models import Technique


TECHNIQUES = [
    {
        'title': 'Raised Bed Gardening',
        'category': 'PLANTING',
        'icon': '🛏️',
        'difficulty': 'BEGINNER',
        'description': 'Growing plants in beds elevated above the ground level, filled with a mix of soil, compost, and other amendments for optimal drainage and aeration.',
        'step_by_step': '1. Choose a location with 6-8 hours of sunlight.\n2. Build or buy raised bed frames (wood, metal, or brick).\n3. Fill with 60% topsoil, 30% compost, 10% perlite or sand.\n4. Water thoroughly before planting.\n5. Plant seeds or seedlings according to spacing guides.\n6. Mulch surface to retain moisture.',
        'tools_needed': 'Raised bed frame or timber boards, topsoil, compost, perlite, trowel, watering can',
        'best_for_crops': 'Vegetables, herbs, strawberries, shallow-root crops',
        'is_it_friendly': True,
    },
    {
        'title': 'Vermicomposting',
        'category': 'COMPOSTING',
        'icon': '🪱',
        'difficulty': 'BEGINNER',
        'description': 'Using earthworms (red wigglers) to convert organic waste into rich compost. Ideal for kitchen scraps and produces castings that are extremely nutrient-dense.',
        'step_by_step': '1. Get a worm bin (wooden or plastic, 30-60 cm deep).\n2. Add bedding: shredded newspaper or cardboard.\n3. Introduce red wiggler worms.\n4. Add kitchen scraps (vegetable peels, coffee grounds, tea bags).\n5. Keep moist but not waterlogged.\n6. Harvest castings every 2-3 months.',
        'tools_needed': 'Worm bin, red wiggler worms, shredded newspaper, kitchen scraps',
        'best_for_crops': 'All gardens, especially container gardens and terraces',
        'is_it_friendly': True,
    },
    {
        'title': 'Drip Irrigation',
        'category': 'WATER',
        'icon': '💧',
        'difficulty': 'INTERMEDIATE',
        'description': 'A water-efficient irrigation method that delivers water directly to plant roots through a network of pipes, tubes, and emitters, reducing evaporation significantly.',
        'step_by_step': '1. Plan your layout — map each crop row.\n2. Install main supply line from water source.\n3. Lay sub-main lines along crop rows.\n4. Attach drip emitters at each plant base.\n5. Install a filter and pressure regulator.\n6. Test for leaks and check flow rates.\n7. Set timer for early morning watering.',
        'tools_needed': 'Main pipe, lateral pipes, drip emitters, pressure regulator, filter, timer',
        'best_for_crops': 'Row crops, orchards, vegetable gardens, dryland farming',
        'is_it_friendly': True,
    },
    {
        'title': 'Companion Planting',
        'category': 'PLANTING',
        'icon': '🤝',
        'difficulty': 'BEGINNER',
        'description': 'Strategic placement of different plant species near each other to improve growth, deter pests, attract pollinators, and maximize space.',
        'step_by_step': '1. Research plant pairs (e.g., tomato + basil, corn + beans + squash).\n2. Plan your garden layout before planting.\n3. Plant companion crops simultaneously or stagger timing.\n4. Observe interactions and note successes.\n5. Adjust combinations each season.',
        'tools_needed': 'Companion planting chart, seeds, basic garden tools',
        'best_for_crops': 'Home gardens, organic farms, polyculture systems',
        'is_it_friendly': True,
    },
    {
        'title': 'Mulching',
        'category': 'SOIL',
        'icon': '🍂',
        'difficulty': 'BEGINNER',
        'description': 'Covering soil surface with organic or inorganic materials to conserve moisture, regulate temperature, suppress weeds, and improve soil health as it breaks down.',
        'step_by_step': '1. Clear weeds from the area.\n2. Water the soil before mulching.\n3. Spread 5-10 cm of mulch material (straw, dried leaves, wood chips).\n4. Keep mulch a few cm away from plant stems.\n5. Replenish as mulch decomposes.',
        'tools_needed': 'Mulch material (straw, leaves, wood chips), rake, gloves',
        'best_for_crops': 'All crops, trees, garden beds, pathways',
        'is_it_friendly': True,
    },
    {
        'title': 'Neem-Based Pest Control',
        'category': 'PEST',
        'icon': '🌿',
        'difficulty': 'BEGINNER',
        'description': 'Using neem oil or neem cake as a natural, organic pesticide and fungicide that disrupts the life cycle of insects without harming beneficial organisms.',
        'step_by_step': '1. Prepare neem oil spray: 5ml neem oil + 1L water + few drops dish soap.\n2. Shake well before use.\n3. Spray on leaves (both sides) in the evening.\n4. Repeat every 7-14 days as preventive.\n5. Apply neem cake to soil as a soil amendment.\n6. Store mixed solution in a cool, dark place.',
        'tools_needed': 'Neem oil or neem cake, spray bottle, dish soap, measuring cup',
        'best_for_crops': 'Vegetables, fruits, ornamentals — all crops',
        'is_it_friendly': True,
    },
    {
        'title': 'Green Manuring',
        'category': 'SOIL',
        'icon': '🌾',
        'difficulty': 'INTERMEDIATE',
        'description': 'Growing specific crops (legumes, grasses) and incorporating them into the soil while still green to increase organic matter and fix atmospheric nitrogen.',
        'step_by_step': '1. Choose green manure crop (cowpea, sunhemp, dhaincha).\n2. Sow seeds after previous crop harvest.\n3. Allow to grow for 6-8 weeks.\n4. Cut and incorporate into soil before flowering.\n5. Wait 2-3 weeks before planting next crop.\n6. Water to speed decomposition.',
        'tools_needed': 'Green manure seeds (cowpea/sunhemp), spade, rake',
        'best_for_crops': 'Rice fields, vegetable plots, orchards during off-season',
        'is_it_friendly': True,
    },
    {
        'title': 'Polyhouse / Greenhouse Farming',
        'category': 'TECH',
        'icon': '🏠',
        'difficulty': 'ADVANCED',
        'description': 'Growing crops in a covered structure with controlled environment — temperature, humidity, light — allowing year-round production and protection from extreme weather.',
        'step_by_step': '1. Select site with good sunlight.\n2. Design structure (GI pipe + UV plastic film or glass).\n3. Install ventilation fans and shade nets.\n4. Set up drip irrigation inside.\n5. Monitor temperature (ideal: 20-28°C for vegetables).\n6. Use soilless or enriched soil media.\n7. Maintain pest exclusion practices.',
        'tools_needed': 'GI pipe frame, UV plastic/polycarbonate sheets, drip system, fans, thermometer',
        'best_for_crops': 'Tomatoes, capsicum, cucumber, flowers, exotic vegetables',
        'is_it_friendly': True,
    },
    {
        'title': 'Crop Rotation',
        'category': 'PLANTING',
        'icon': '🔄',
        'difficulty': 'INTERMEDIATE',
        'description': 'Systematically changing what crops are planted in each area each season to break pest cycles, prevent nutrient depletion, and improve long-term soil health.',
        'step_by_step': '1. Divide your farm into 3-4 sections.\n2. Plan a 3-4 year rotation sequence.\n3. Typical sequence: Legumes → Leafy greens → Root vegetables → Fruiting crops.\n4. Keep records of what was planted where.\n5. Test soil annually to track improvement.',
        'tools_needed': 'Farm map, notebook for records, soil testing kit',
        'best_for_crops': 'Any multi-crop farm or large garden',
        'is_it_friendly': True,
    },
    {
        'title': 'Rainwater Harvesting',
        'category': 'WATER',
        'icon': '🌧️',
        'difficulty': 'INTERMEDIATE',
        'description': 'Collecting and storing rainwater from rooftops, land surface, or other catchments for use in irrigation, reducing dependence on groundwater or municipal supply.',
        'step_by_step': '1. Identify catchment area (rooftop area best).\n2. Install gutters and downspouts.\n3. Add first-flush diverter to remove initial dirty water.\n4. Connect to storage tank (1000-5000 litre tanks).\n5. Install overflow pipe back to ground.\n6. Use gravity or pump to distribute to garden.\n7. Clean tank every monsoon season.',
        'tools_needed': 'Gutters, downspouts, first-flush diverter, storage tanks, pipes',
        'best_for_crops': 'All farm types, especially in Kerala where annual rainfall is 2500-3000mm',
        'is_it_friendly': True,
    },
    {
        'title': 'Composting (Hot Method)',
        'category': 'COMPOSTING',
        'icon': '♨️',
        'difficulty': 'INTERMEDIATE',
        'description': 'Rapid composting using layered green and brown organic materials in a way that generates heat (55-65°C) to speed decomposition and kill pathogens and weed seeds.',
        'step_by_step': '1. Create a pile at least 1m³.\n2. Layer: 3 parts browns (dry leaves, straw, cardboard) + 1 part greens (kitchen scraps, fresh cut grass).\n3. Moisten each layer.\n4. Turn pile every 3-5 days.\n5. Monitor temperature — should reach 55-65°C.\n6. Compost is ready in 4-8 weeks (dark, earthy smell, crumbly texture).',
        'tools_needed': 'Compost bin or open area, pitchfork, thermometer, water source',
        'best_for_crops': 'All farms, especially with large quantities of organic waste',
        'is_it_friendly': True,
    },
    {
        'title': 'Integrated Pest Management (IPM)',
        'category': 'PEST',
        'icon': '🐞',
        'difficulty': 'ADVANCED',
        'description': 'A holistic pest management strategy combining biological, cultural, physical, and chemical methods to minimize pesticide use while effectively managing pests.',
        'step_by_step': '1. Monitor crops regularly (weekly scouting).\n2. Set action thresholds before treatment.\n3. Use biological controls first (predatory insects, Bt spray).\n4. Apply cultural controls (remove infected plants, clean tools).\n5. Use physical traps (yellow sticky traps, pheromone traps).\n6. Reserve chemical pesticides as last resort.\n7. Keep detailed pest management logs.',
        'tools_needed': 'Magnifying glass, sticky traps, pheromone traps, Bt spray, pest log book',
        'best_for_crops': 'Commercial farms, organic certified plots, vegetable farms',
        'is_it_friendly': True,
    },
]


class Command(BaseCommand):
    help = 'Seed the database with farming techniques'

    def handle(self, *args, **options):
        created = 0
        updated = 0
        for t in TECHNIQUES:
            obj, was_created = Technique.objects.update_or_create(
                title=t['title'],
                defaults={k: v for k, v in t.items() if k != 'icon'},
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Techniques seeded: {created} created, {updated} updated.'
            )
        )