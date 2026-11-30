"""Unit tests for negation-scoped tokenization, stopword filtering, and zero length features."""

from __future__ import annotations

from ml_engine.features import (
    STRUCTURAL_FEATURE_NAMES,
    ClauseFeaturizer,
    apply_negation_scope,
    has_length_proxy_features,
    readable_feature_name,
)


def test_negation_window_prefixes_up_to_14_content_tokens() -> None:
    """Negation cue prefixes exactly 14 subsequent content tokens and stops at token 15."""
    words = [f"tok{i}" for i in range(1, 17)]
    clause = "We do not " + " ".join(words)
    scoped = apply_negation_scope(clause, window=14).split()

    for i in range(1, 15):
        assert f"NEG_tok{i}" in scoped
    assert "tok15" in scoped
    assert "NEG_tok15" not in scoped
    assert "tok16" in scoped


def test_punctuation_terminates_negation_scope() -> None:
    """Clause boundary punctuation (. ! ? ; : \\n) immediately terminates NEG_ prefixing."""
    clause = "We never sell personal data; third-party advertisers sponsor public newsletters."
    scoped = apply_negation_scope(clause, window=14).split()

    assert "NEG_sell" in scoped
    assert "NEG_personal" in scoped
    assert "NEG_data" in scoped
    assert "third_party" in scoped
    assert "NEG_third_party" not in scoped
    assert "advertisers" in scoped
    assert "NEG_advertisers" not in scoped


def test_contrast_conjunctions_terminate_negation_scope() -> None:
    """Contrast words (except, unless, but, however, although, whereas) end negation scope."""
    clause = "We do not share contact lists, except with third-party marketing brokers."
    scoped = apply_negation_scope(clause, window=14).split()

    assert "NEG_share" in scoped
    assert "NEG_contact" in scoped
    assert "except" in scoped
    assert "third_party" in scoped
    assert "NEG_third_party" not in scoped
    assert "brokers" in scoped
    assert "NEG_brokers" not in scoped


def test_stacked_verbs_and_stopwords_do_not_burn_window() -> None:
    """Non-negation stopwords are stripped without consuming the 14-token negation budget."""
    clause = (
        "We do not sell, rent, lease, trade, license, or broker any of your "
        "personal records to third-party advertisers."
    )
    scoped = apply_negation_scope(clause, window=14).split()

    # Stopwords stripped
    for sw in ("we", "do", "or", "any", "of", "your", "to"):
        assert sw not in scoped

    # All 6 verbs + object + target remain within the 14 content-token window
    for target in ("sell", "rent", "lease", "trade", "license", "broker", "third_party", "advertisers"):
        assert f"NEG_{target}" in scoped


def test_featurizer_excludes_length_proxies_and_maps_readable_names() -> None:
    """Feature names include TF-IDF + 22 structural cues and zero length proxies."""
    corpus = [
        "We never sell personal data to third-party advertisers.",
        "We never sell user records to third-party brokers.",
        "Subscription renews automatically via UPI AutoPay at INR 999.",
        "Subscription renews automatically via UPI AutoPay at INR 499.",
    ]
    featurizer = ClauseFeaturizer(max_tfidf_features=200, negation_window=14)
    mat = featurizer.fit_transform(corpus)
    names = featurizer.feature_names()

    assert mat.shape[0] == 4
    assert mat.shape[1] == len(names)
    assert len(STRUCTURAL_FEATURE_NAMES) == 22
    assert names[-22:] == list(STRUCTURAL_FEATURE_NAMES)
    assert has_length_proxy_features(names) is False

    assert readable_feature_name("NEG_sell") == "not … sell"
    assert readable_feature_name("NEG_third_party NEG_advertisers") == "not … third-party advertisers"
    assert readable_feature_name("non_refundable") == "non-refundable"
