from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .mission_data import MISSIONS


SPACE_PHOTOS = [
    {
        'name': 'Earth', 'label': 'OUR HOME WORLD',
        'image': 'learning/photos/earth.jpg',
        'alt': 'Earth against black space, with Africa, blue oceans, white clouds and Antarctica visible.',
        'title': 'A whole world in one frame.',
        'caption': 'Photographed by the Apollo 17 crew on their journey to the Moon in December 1972, this view brings Africa, the surrounding oceans and Antarctica into a single frame. White cloud systems sweep across land and sea, revealing patterns that are difficult to see from the ground.',
        'prompt': 'Look closer: trace the coastline of Africa, then compare the colours of land, ocean and cloud.',
        'credit': 'NASA / Apollo 17 crew',
        'source': 'https://www.nasa.gov/image-article/apollo-17-blue-marble/',
    },
    {
        'name': 'Mars', 'label': 'A WORLD OF CONTRASTS',
        'image': 'learning/photos/mars.jpg',
        'alt': 'A global view of Mars showing rusty plains, dark surface markings and a bright polar region.',
        'title': 'Read the landscape of another world.',
        'caption': 'This global colour mosaic assembles spacecraft images into a detailed view of Mars. Rust-coloured terrain gives way to darker markings, while a bright polar region stands out near the top. The long, rugged features across the lower part of the image invite a closer look at the shape of the surface.',
        'prompt': 'Look closer: find three different surface textures. What questions would you ask about how they formed?',
        'credit': 'NASA / JPL / USGS',
        'source': 'https://science.nasa.gov/photojournal/global-color-views-of-mars/',
    },
    {
        'name': 'Jupiter', 'label': 'PATTERNS IN THE CLOUDS',
        'image': 'learning/photos/jupiter.jpg',
        'alt': 'A reconstructed globe of Jupiter with pale cloud bands, swirling storms and a small moon shadow.',
        'title': 'Follow the swirls and stripes.',
        'caption': 'Built from four Cassini spacecraft images taken in December 2000, this simulated globe presents Jupiter as a whole planet. Cream, brown and blue-grey cloud bands wrap around its face. A small dark dot is the shadow of the moon Europa, adding a striking detail to the patterned atmosphere.',
        'prompt': 'Look closer: compare the straight-looking bands with the curled cloud patterns between them.',
        'credit': 'NASA / JPL / University of Arizona',
        'source': 'https://science.nasa.gov/photojournal/pj-high-resolution-globe-of-jupiter/',
    },
    {
        'name': 'Saturn', 'label': 'RINGS IN THE SPOTLIGHT',
        'image': 'learning/photos/saturn.jpg',
        'alt': 'Saturn and its broad, thin rings against black space, with a ring shadow across the planet.',
        'title': 'A portrait framed by rings.',
        'caption': 'Cassini captured this view of Saturn with its rings stretching far beyond the softly banded globe. Bright and dark divisions give the rings a layered appearance, while a shadow crosses the planet. The picture makes an excellent starting point for thinking about light, shadow and perspective in space.',
        'prompt': 'Look closer: follow the rings across the image. Where do they pass in front of the planet, and where do they disappear behind it?',
        'credit': 'NASA / JPL / Space Science Institute',
        'source': 'https://science.nasa.gov/resource/saturn-four-years-on/',
    },
]


@require_http_methods(['GET', 'POST'])
def signup(request):
    if request.user.is_authenticated:
        return redirect('learning:home')
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('learning:login')
    return render(request, 'registration/signup.html', {'form': form})


def home(request):
	subjects = [
		{
			'number': '01',
			'name': 'Science',
			'description': 'Explore the world, from atoms to galaxies. Start with our Solar System: compare planetary landscapes, notice patterns and turn your observations into questions.',
			'route': 'learning:science',
		},
		{
			'number': '02',
			'name': 'Mathematics',
			'description': 'Start with numbers and shapes, then practise algebraic expansion, trigonometry and introductory calculus.',
			'route': 'learning:mathematics',
		},
		{
			'number': '03',
			'name': 'English',
			'description': 'Build confidence with sentences and paragraphs, then study essays, poetry and Shakespearean language.',
			'route': 'learning:english',
		},
		{
			'number': '04',
			'name': 'Django',
			'description': 'Follow a web request through URLs, views, templates and models, then build your first page.',
			'route': 'learning:django',
		},
		{
			'number': '05',
			'name': 'Finance',
			'description': 'Learn to budget, save and compare costs. Use the spending tracker to see where your money goes.',
			'route': 'learning:finance',
		},
		{
			'number': '06',
			'name': 'Piano',
			'description': 'Paste your teacher’s instructions and turn them into a practice checklist.',
			'route': 'learning:piano',
		},
	]
	return render(request, 'learning/home.html', {'subjects': subjects, 'space_photos': SPACE_PHOTOS, 'missions': MISSIONS})


def science(request):
	return render(request, 'learning/science.html', {'space_photos': SPACE_PHOTOS})

def solar_system(request):
    return redirect('/static/solar-system.html')
