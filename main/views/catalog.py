from django.shortcuts import render

from django.db.models import Count
from django.utils.timezone import localdate

from main.models import Location, Review, Shaurma, ShaurmaCategory, Stock, ShaurmaImage
from main.search import search_products
from cart.models import Order
from cart.models import Cart


def _get_cart_quantity_map(request):
	if request.user.is_authenticated:
		rows = Cart.objects.filter(user=request.user).values_list('item_id', 'quanity')
	else:
		if not request.session.session_key:
			request.session.save()
		rows = Cart.objects.filter(session_key=request.session.session_key).values_list('item_id', 'quanity')

	return {item_id: qty for item_id, qty in rows}


def index( request ):
	mode = request.GET.get('mode')  # 'featured' or 'popular'
	try:
		limit = int(request.GET.get('limit', 6))
	except (TypeError, ValueError):
		limit = 6

	today = localdate()
	stocks = Stock.objects.filter(date_start__lte=today, date_end__gte=today).order_by('date_end', 'pk')[:3]

	if mode == 'featured':
		shaurma = Shaurma.objects.filter(is_featured=True, is_available=True)[:limit]
	else:
		featured = Shaurma.objects.filter(is_featured=True, is_available=True)
		if featured.exists():
			shaurma = featured[:limit]
		else:
			popular_ids = Order.objects.values('shaurma').annotate(cnt=Count('id')).order_by('-cnt').values_list('shaurma', flat=True)[:limit]
			shaurma = Shaurma.objects.filter(id__in=list(popular_ids), is_available=True)

	ctx = {
		'shaurma': shaurma,
		'stocks': stocks,
		'locations': Location.objects.order_by('-created_at', '-pk')[:3],
		'cart_quantities': _get_cart_quantity_map(request),
	}
	return render( request, 'main/index.jinja', context = ctx )


def catalog(request):
	categories = ShaurmaCategory.objects.prefetch_related('shaurmas')

	ctx = {
		'categories': [category for category in categories if category.shaurmas.all()],
		'cart_quantities': _get_cart_quantity_map(request),
	}
	return render( request, 'main/catalog.jinja', context = ctx )


def product( request, slug ):
	product = Shaurma.objects.get( slug = slug )
	reviews = Review.objects.filter( shaurma = product.id )
	photos  = ShaurmaImage.objects.filter( shaurma = product.id )

	ctx = {
		'product': product,
		'reviews': reviews,
		'photos' : photos,
		'cart_quantities': _get_cart_quantity_map(request),
	}

	return render( request, 'main/product.jinja', context = ctx )


def search(request):
	query = request.GET.get('search', '').strip()
	ctx = {'query': query}

	if query:
		results = search_products(query)
		if results:
			ctx['search'] = f'Найдено по запросу "{query}"'
			ctx['shaurma'] = results
			ctx['cart_quantities'] = _get_cart_quantity_map(request)
		else:
			ctx['search'] = f'По запросу "{query}" ничего не найдено'
	else:
		ctx['search'] = 'Пустой запрос, искать нечего' if 'search' in request.GET else 'Введите запрос'

	return render(request, 'main/search.jinja', context=ctx)
