"""Regression tests for gaps found by mutation testing with mutmut."""

from dataclasses import dataclass
from dataclasses import field

from data_structures.linked_list.is_palindrome import ListNode
from data_structures.linked_list.is_palindrome import is_palindrome
from data_structures.linked_list.is_palindrome import is_palindrome_dict
from data_structures.linked_list.is_palindrome import is_palindrome_stack
from maths.prime_check import is_prime
from searches.binary_search import binary_search_by_recursion
from searches.binary_search import bisect_left
from searches.binary_search import bisect_right
from searches.binary_search import exponential_search
from searches.binary_search import insort_left
from searches.binary_search import insort_right
from sorts.bubble_sort import bubble_sort_iterative
from sorts.bubble_sort import bubble_sort_recursive


@dataclass(order=True)
class Keyed:
    key: int
    label: str = field(compare=False)


def test_bisect_respects_explicit_empty_hi() -> None:
    assert bisect_left([0, 5, 7], 6, 0, 0) == 0
    assert bisect_right([0, 5, 7], 6, 0, 0) == 0


def test_binary_search_by_recursion_uses_default_bounds() -> None:
    assert binary_search_by_recursion([1, 2, 3], 1) == 0
    assert binary_search_by_recursion([0, 5, 7, 10, 15], 0) == 0
    assert binary_search_by_recursion([0, 5, 7, 10, 15], 15) == 4
    assert binary_search_by_recursion([0, 5, 7, 10, 15], 15, 0, 0) == -1


def test_exponential_search_handles_values_outside_collection() -> None:
    assert exponential_search([0, 1, 2, 3], 99) == -1
    assert exponential_search([0, 5, 7, 10, 15], 100) == -1


def test_bubble_sort_preserves_equal_key_order() -> None:
    items = [Keyed(2, "a"), Keyed(1, "b"), Keyed(2, "c"), Keyed(1, "d")]
    expected = ["b", "d", "a", "c"]
    assert [item.label for item in bubble_sort_iterative(items.copy())] == expected
    assert [item.label for item in bubble_sort_recursive(items.copy())] == expected


def test_insert_functions_respect_the_first_position() -> None:
    left = [5, 7]
    insort_left(left, 3)
    assert left == [3, 5, 7]
    right = [5, 7]
    insort_right(right, 3)
    assert right == [3, 5, 7]


def test_prime_check_rejects_composite_squares() -> None:
    assert not is_prime(25)
    assert not is_prime(49)
    assert not is_prime(121)


def test_linked_list_palindrome_rejects_false_positives() -> None:
    head = ListNode(1, ListNode(2, ListNode(3, ListNode(1))))
    assert not is_palindrome(head)
    head = ListNode(1, ListNode(2, ListNode(3, ListNode(1))))
    assert not is_palindrome_stack(head)
    head = ListNode(1, ListNode(1, ListNode(2, ListNode(3))))
    assert not is_palindrome_dict(head)
    head = ListNode(1, ListNode(1, ListNode(1, ListNode(2, ListNode(1, ListNode(1))))))
    assert not is_palindrome(head)
