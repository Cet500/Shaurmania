from django.shortcuts import get_object_or_404, render
from django.utils.timezone import localdate

from main.models import Stock


def stocks(request):
    today = localdate()
    active, upcoming, past = [], [], []
    for offer in Stock.objects.order_by('date_start', 'name'):
        if offer.date_end < today:
            past.append(offer)
        elif offer.date_start > today:
            upcoming.append(offer)
        else:
            active.append(offer)

    groups = [
        ('Действующие акции', sorted(active, key=lambda offer: offer.date_end)),
        ('Скоро', upcoming),
        ('Архив акций', sorted(past, key=lambda offer: offer.date_end, reverse=True)),
    ]
    return render(request, 'main/stocks.jinja', {
        'groups': [(title, items) for title, items in groups if items],
    })


def stock(request, slug):
    return render(request, 'main/stock.jinja', {
        'stock': get_object_or_404(Stock, slug=slug),
        'today': localdate(),
    })
