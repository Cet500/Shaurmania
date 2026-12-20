from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localdate

from main.factories import (
    LocationFactory,
    NewsFactory,
    NewsTagFactory,
    ReviewFactory,
    ShaurmaFactory,
    StockFactory,
    UserFactory,
)


class PublicPagesTest(TestCase):
    def test_homepage_recommendations_and_offers(self):
        today = localdate()
        item = ShaurmaFactory(is_featured=True, is_available=True)
        place = LocationFactory()
        for offset in (-1, 0, 1):
            day = today + timedelta(days=offset)
            StockFactory(name=f'Предложение {day}', date_start=day, date_end=day)
        response = self.client.get(reverse('index'))
        self.assertContains(response, reverse('product', kwargs={'slug': item.slug}))
        self.assertContains(response, reverse('cart_remove', args=[item.pk]))
        self.assertContains(response, reverse('location', kwargs={'slug': place.slug}))
        self.assertContains(response, f'Предложение {today}')
        self.assertNotContains(response, f'Предложение {today - timedelta(days=1)}')
        self.assertNotContains(response, f'Предложение {today + timedelta(days=1)}')

    def test_public_pages_ok(self):
        urls = [
            'index', 'catalog', 'about', 'docs', 'privacy_policy', 'user_agreement', 'user_consent',
            'license', 'add_license_1', 'san_rules', 'codex', 'decree', 'feedback', 'locations', 'news',
            'login', 'reg', 'stocks'
        ]
        for name in urls:
            with self.subTest(name=name):
                resp = self.client.get(reverse(name))
                self.assertEqual(resp.status_code, 200)

    def test_search(self):
        item = ShaurmaFactory(name='Говяжья', compound='Лаваш, говядина', price=350, weight=300)
        ShaurmaFactory(name='Овощная')
        resp = self.client.get(reverse('search'), {'search': 'Гов'})
        self.assertContains(resp, item.thumbnail_sm.url)
        self.assertContains(resp, item.name)
        self.assertContains(resp, item.compound)
        self.assertContains(resp, '350₽ / 300гр')
        self.assertContains(resp, reverse('product', kwargs={'slug': item.slug}))
        self.assertNotContains(resp, 'Овощная')
        self.assertContains(resp, 'main/js/src/cart.js', count=1)
        add_url = reverse('cart_add', args=[item.pk])
        self.assertContains(resp, add_url)
        added = self.client.get(add_url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(added.json()['count'], 1)
        resp = self.client.get(reverse('search'), {'search': 'Гов'})
        self.assertContains(resp, f'<span class="btn-cart-counter" data-cart-inline-qty data-cart-item="{item.pk}">1</span>', html=True)

    def test_search_word_forms_and_typos(self):
        item = ShaurmaFactory(name='Вегетарианская шаурма')
        other = ShaurmaFactory(name='Пиксельная шаурма')
        for query in ['ШАУРМА', 'ШаУрМу', 'шаурмой', 'шаурм', 'шаурмма', 'шаумра', 'шурма']:
            with self.subTest(query=query):
                resp = self.client.get(reverse('search'), {'search': query})
                self.assertContains(resp, item.name)
                self.assertContains(resp, other.name)
        for query in ['вегетарианскую шаурму', 'ШАУРМЫ,  вегетарианской']:
            with self.subTest(query=query):
                resp = self.client.get(reverse('search'), {'search': query})
                self.assertContains(resp, item.name)
                self.assertNotContains(resp, other.name)

    def test_search_equivalent_letters(self):
        item = ShaurmaFactory(name='Зелёный лаваш')
        resp = self.client.get(reverse('search'), {'search': 'зеленого лаваша'})
        self.assertContains(resp, item.name)

    def test_search_unavailable(self):
        ShaurmaFactory(name='Морская', is_available=False)
        resp = self.client.get(reverse('search'), {'search': 'Морская'})
        self.assertContains(resp, 'Временно недоступно')
        self.assertNotContains(resp, 'data-cart-action="add"')

    def test_search_without_results(self):
        for params, message in [
            ({}, 'Введите запрос'),
            ({'search': '   '}, 'Пустой запрос'),
            ({'search': 'Блюдо'}, 'ничего не найдено'),
        ]:
            with self.subTest(params=params):
                resp = self.client.get(reverse('search'), params)
                self.assertContains(resp, message)
                self.assertNotContains(resp, 'block-shaurma__content')


class CatalogAndDetailsTest(TestCase):
    def test_catalog_navigation_and_actions(self):
        item = ShaurmaFactory(name='Буртуч', price=320, weight=370)
        hidden = ShaurmaFactory(name='Сезонная', category=item.category, is_available=False)
        response = self.client.get(reverse('catalog'))
        self.assertContains(response, f'href="#category-{item.category_id}"')
        self.assertContains(response, f'id="category-{item.category_id}"')
        self.assertContains(response, reverse('product', kwargs={'slug': item.slug}))
        self.assertContains(response, '320 ₽')
        self.assertContains(response, '370 г')
        self.assertContains(response, reverse('cart_add', args=[item.pk]))
        self.assertContains(response, 'Временно недоступно')
        self.assertNotContains(response, f'href="{reverse("cart_add", args=[hidden.pk])}"')

    def test_news_topics_and_detail(self):
        tag = NewsTagFactory()
        article = NewsFactory(is_shown=True, tags=[tag], picture=None, is_important=True)
        other = NewsFactory(is_shown=True, tags=[], picture=None)
        listing = self.client.get(reverse('news_by_tag', kwargs={'tag_slug': tag.slug}))
        self.assertContains(listing, article.title)
        self.assertNotContains(listing, other.title)
        self.assertContains(listing, 'Важно')
        self.assertContains(listing, 'main/img/news/default.png')
        detail = self.client.get(reverse('news_detail', kwargs={'slug': article.slug}))
        self.assertContains(detail, tag.name)
        self.assertContains(detail, article.rich_content)

    def test_location_hours_and_pagination(self):
        item = LocationFactory(address='А', open_hours='09:00', close_hours='22:30')
        for i in range(5):
            LocationFactory(address=f'Б {i}', name=f'Кафе {i}')
        listing = self.client.get(reverse('locations'))
        self.assertContains(listing, '09:00 – 22:30')
        self.assertContains(listing, 'href="?page=2"')
        page = self.client.get(reverse('locations'), {'page': 2}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertContains(page, 'Кафе 4')
        self.assertContains(page, 'href="?page=1"')
        detail = self.client.get(reverse('location', kwargs={'slug': item.slug}))
        self.assertContains(detail, '09:00 – 22:30')

    def test_product_detail(self):
        item = ShaurmaFactory()
        resp = self.client.get(reverse('product', kwargs={'slug': item.slug}))
        self.assertEqual(resp.status_code, 200)

    def test_stocks_list_and_detail(self):
        stock = StockFactory()
        resp_list = self.client.get(reverse('stocks'))
        self.assertEqual(resp_list.status_code, 200)
        resp_detail = self.client.get(reverse('stock', kwargs={'slug': stock.slug}))
        self.assertEqual(resp_detail.status_code, 200)

    def test_offer_dates_and_status(self):
        today = localdate()
        for offset, title, status in [
            (-1, 'Архив акций', 'Акция завершена'),
            (0, 'Действующие акции', 'Акция действует'),
            (1, 'Скоро', 'Скоро'),
        ]:
            day = today + timedelta(days=offset)
            offer = StockFactory(name=f'Акция {day}', date_start=day, date_end=day)
            detail = reverse('stock', kwargs={'slug': offer.slug})
            listing = self.client.get(reverse('stocks'))
            self.assertContains(listing, title)
            self.assertContains(listing, detail)
            response = self.client.get(detail)
            self.assertContains(response, status)
            self.assertContains(response, f'Только {day:%d.%m.%Y}')

    def test_empty_offers(self):
        self.assertContains(self.client.get(reverse('stocks')), 'Акций пока нет')
        self.assertEqual(self.client.get(reverse('stock', kwargs={'slug': 'missing'})).status_code, 404)


class AjaxBranchesTest(TestCase):
    def test_address_ajax(self):
        resp = self.client.get(reverse('locations'), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)

    def test_feedback_ajax(self):
        review = ReviewFactory()
        ReviewFactory(shaurma=None, text='Отзыв без привязки к блюду')
        resp = self.client.get(reverse('feedback'), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertContains(resp, 'class="part-comment__product"', count=1)
        self.assertContains(resp, reverse('product', kwargs={'slug': review.shaurma.slug}))
        self.assertContains(resp, review.shaurma.name)
        self.assertContains(resp, 'Отзыв без привязки к блюду')


class UserPagesTest(TestCase):
    def test_user_profile_open(self):
        user = UserFactory(is_open=True)
        resp = self.client.get(reverse('user', kwargs={'username': user.username}))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, user.email)
        self.assertNotContains(resp, 'id="order-history"')

    def test_user_profile_closed_for_stranger(self):
        user = UserFactory(is_open=False)
        resp = self.client.get(reverse('user', kwargs={'username': user.username}))
        # redirect to user_closed
        self.assertEqual(resp.status_code, 302)

    def test_user_profile_owner_can_view(self):
        user = UserFactory(is_open=False)
        self.client.force_login(user)
        resp = self.client.get(reverse('user', kwargs={'username': user.username}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, user.email)
        self.assertContains(resp, 'Пока нет заказов')


class AuthFlowTest(TestCase):
    def test_registration_shows_validation_errors(self):
        response = self.client.post(reverse('reg'), {
            'name': 'Анна', 'username': 'anna', 'email': 'invalid',
            'password1': 'example-a', 'password2': 'example-b',
        })
        self.assertContains(response, 'id="id_email_error"')
        self.assertContains(response, 'Пароли не совпадают')

    def test_logout_redirects(self):
        resp = self.client.get(reverse('logout'))
        self.assertEqual(resp.status_code, 302)

    def test_login_get_and_reg_get(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('reg')).status_code, 200)

    def test_login_with_client_login_helper(self):
        user = UserFactory(password='secret123')
        logged_in = self.client.login(username=user.username, password='secret123')
        self.assertTrue(logged_in)
