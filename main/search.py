import re

from snowballstemmer import stemmer

from main.models import Shaurma


def _words(text):
    return re.findall(r'[^\W_]+', text.casefold().replace('ё', 'е'))


def _one_typo(left, right):
    """Allow one replacement, missing letter or adjacent swap in longer words."""
    if max(len(left), len(right)) < 5 or abs(len(left) - len(right)) > 1:
        return False
    if len(left) > len(right):
        left, right = right, left
    for i, (a, b) in enumerate(zip(left, right)):
        if a == b:
            continue
        if len(left) != len(right):
            return left[i:] == right[i + 1:]
        return (left[i + 1:] == right[i + 1:] or
                (left[i:i + 2] == right[i:i + 2][::-1] and left[i + 2:] == right[i + 2:]))
    return True


def search_products(query):
    terms = set(_words(query))
    if not terms:
        return []

    russian = stemmer('russian')
    stems = {term: russian.stemWord(term) for term in terms}
    matches = []
    for product in Shaurma.objects.all():
        words = _words(product.name)
        roots = set(russian.stemWords(words))
        if all(
            stems[term] in roots or any(term in word or _one_typo(term, word) for word in words)
            for term in terms
        ):
            matches.append(product)
    return matches
