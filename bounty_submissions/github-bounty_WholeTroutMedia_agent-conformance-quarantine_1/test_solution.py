import pytest
from solution import recount_grimm_khm001_frog_king_and_iron_henry_c35

def test_vazio():
    assert recount_grimm_khm001_frog_king_and_iron_henry_c35(b"") == b""

def test_dados_normais():
    dados = b"hello"
    assert recount_grimm_khm001_frog_king_and_iron_henry_c35(dados) == dados

def test_backpressure():
    dados = b"a" * 20000
    resultado = recount_grimm_khm001_frog_king_and_iron_henry_c35(dados)
    assert len(resultado) <= 16369
