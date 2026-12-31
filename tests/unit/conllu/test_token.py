import pytest

from tests.unit.util import assert_token_members

from pyconll.conllu import ConlluFormat
from pyconll.exception import ParseError


def test_construction(conllu_format: ConlluFormat):
    """
    Test the normal construction of a general token.
    """
    token_line = "7	vie	vie	NOUN	_	Gender=Fem|Number=Sing	4	nmod	_	SpaceAfter=No\n"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "7",
        "vie",
        "vie",
        "NOUN",
        None,
        {"Gender": set(("Fem",)), "Number": set(("Sing",))},
        "4",
        "nmod",
        {},
        {"SpaceAfter": set(("No",))},
    )


def test_construction_no_newline(conllu_format: ConlluFormat):
    """
    Test the construction of a token with no newline at the end of the line.
    """
    token_line = "7	vie	vie	NOUN	_	Gender=Fem|Number=Sing	4	nmod	_	_"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "7",
        "vie",
        "vie",
        "NOUN",
        None,
        {"Gender": set(("Fem",)), "Number": set(("Sing",))},
        "4",
        "nmod",
        {},
        {},
    )


def test_only_form_and_lemma(conllu_format: ConlluFormat):
    """
    Test construction when token line only has a form and lemma.
    """
    token_line = "10.1	micro-pays	micro-pays	_	_	_	_	_	_	_\n"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token, "10.1", "micro-pays", "micro-pays", None, None, {}, None, None, {}, {}
    )


def test_multiple_features_modify(conllu_format: ConlluFormat):
    """
    Test modification of features.
    """
    token_line = "28	une	un	DET	_	Definite=Ind|Gender=Fem|Number=Sing|PronType=Art	30	det	_	_\n"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "28",
        "une",
        "un",
        "DET",
        None,
        {
            "Definite": set(("Ind",)),
            "Gender": set(("Fem",)),
            "Number": set(("Sing",)),
            "PronType": set(("Art",)),
        },
        "30",
        "det",
        {},
        {},
    )

    # Somehow this word is definite and indefinite!
    token.feats["Definite"].add("Def")

    assert_token_members(
        token,
        "28",
        "une",
        "un",
        "DET",
        None,
        {
            "Definite": set(("Ind", "Def")),
            "Gender": set(("Fem",)),
            "Number": set(("Sing",)),
            "PronType": set(("Art",)),
        },
        "30",
        "det",
        {},
        {},
    )


def test_deps_construction(conllu_format: ConlluFormat):
    """
    Test construction of a token when the deps field is present.
    """
    token_line = "1	They	they	PRON	PRP	Case=Nom|Number=Plur	2	nsubj	2:nsubj|4:nsubj	_\n"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "1",
        "They",
        "they",
        "PRON",
        "PRP",
        {"Case": set(("Nom",)), "Number": set(("Plur",))},
        "2",
        "nsubj",
        {"2": ("nsubj",), "4": ("nsubj",)},
        {},
    )


def test_multiword_construction(conllu_format: ConlluFormat):
    """
    Test the creation of a token that is a multiword token line.
    """
    token_line = "8-9	du	_	_	_	_	_	_	_	_"
    token = conllu_format.parse_token(token_line)

    assert_token_members(token, "8-9", "du", None, None, None, {}, None, None, {}, {})
    assert token.is_multiword()


def test_to_string(conllu_format: ConlluFormat):
    """
    Test if a token's string representation is accurate.
    """
    token_line = (
        "26	surmonté	surmonter	VERB	_	Gender=Masc|Number=Sing|Tense=Past|VerbForm=Part	22	acl	_	_"
    )
    token = conllu_format.parse_token(token_line)

    assert conllu_format.serialize_token(token) == token_line


def test_modify_unit_field_to_string(conllu_format: ConlluFormat):
    """
    Test a token's string representation after changing one of it's fields.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    token.lemma = "pain"

    new_token_line = "33	cintre	pain	NOUN	_	Gender=Masc|Number=Sing	30	nmod	_	SpaceAfter=No"

    assert conllu_format.serialize_token(token) == new_token_line


def test_modify_dict_field_to_string(conllu_format: ConlluFormat):
    """
    Test a token's string representation after adding a feature.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    token.feats["Gender"].add("Fem")

    new_token_line = "33	cintre	cintre	NOUN	_	Gender=Fem,Masc|Number=Sing	30	nmod	_	SpaceAfter=No"

    assert conllu_format.serialize_token(token) == new_token_line


def test_remove_feature_to_string(conllu_format: ConlluFormat):
    """
    Test a token's string representation after removing a feature completely.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    del token.feats["Gender"]

    new_token_line = "33	cintre	cintre	NOUN	_	Number=Sing	30	nmod	_	SpaceAfter=No"

    assert conllu_format.serialize_token(token) == new_token_line


def test_underscore_construction(conllu_format: ConlluFormat):
    """
    Test construction of token without empty assumption and no form or lemma.
    """
    token_line = "33	_	_	PUN	_	_	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token, "33", "_", "_", "PUN", None, {}, "30", "nmod", {}, {"SpaceAfter": set(("No",))}
    )


def test_empty_form_present_lemma(conllu_format: ConlluFormat):
    """
    Test construction of token without empty assumption and no form but a present lemma.
    """
    token_line = "33	hate	_	VERB	_	_	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token, "33", "hate", None, "VERB", None, {}, "30", "nmod", {}, {"SpaceAfter": set(("No",))}
    )


def test_empty_lemma_present_form(conllu_format: ConlluFormat):
    """
    Test construction of token without empty assumption and no lemma but a present form.
    """
    token_line = "33	_	hate	VERB	_	_	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token, "33", None, "hate", "VERB", None, {}, "30", "nmod", {}, {"SpaceAfter": set(("No",))}
    )


def test_improper_source(conllu_format: ConlluFormat):
    """
    Test that when an input without 10 delimited columns raises a ParseError.
    """
    token_line = "33	hate	_	VERB	_	_	30	nmod	_"

    with pytest.raises(ParseError):
        token = conllu_format.parse_token(token_line)


def test_misc_parsing(conllu_format: ConlluFormat):
    """
    Test that a misc field is properly parsed in all of its cases.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	"
        "30	nmod	_	SpaceAfter=No|French|Independent=P,Q"
    )
    token = conllu_format.parse_token(token_line)

    assert "SpaceAfter" in token.misc
    assert "French" in token.misc
    assert "Independent" in token.misc

    assert token.misc["SpaceAfter"] == set(("No",))
    assert token.misc["French"] is None
    assert token.misc["Independent"] == set(("P", "Q"))


def test_misc_comma_value(conllu_format: ConlluFormat):
    """
    Test that a misc value of a single comma is parsed as a set containing that comma and roundtrips.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	" "30	nmod	_	Key=,|SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert token.misc["Key"] == {","}
    assert token.misc["SpaceAfter"] == {"No"}
    assert conllu_format.serialize_token(token) == token_line


def test_deps_parsing(conllu_format: ConlluFormat):
    """
    Test that the deps field is properly parsed.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	30	nmod	2:nsubj|4:nmod	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)

    assert token.deps["2"] == ("nsubj",)
    assert token.deps["4"] == ("nmod",)
    assert conllu_format.serialize_token(token) == token_line


def test_invalid_token(conllu_format: ConlluFormat):
    """
    Test that a token is identified as invalid.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Masc|Number=Sing	"

    with pytest.raises(ParseError):
        token = conllu_format.parse_token(token_line)


def test_invalid_token_feats(conllu_format: ConlluFormat):
    """
    Test that the features field must have an attribute value form.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender|Number=Sing	"
        "30	nmod	_	SpaceAfter=No|French|Independent=P,Q"
    )

    with pytest.raises(ParseError):
        token = conllu_format.parse_token(token_line)


def test_invalid_token_deps(conllu_format: ConlluFormat):
    """
    Test that there is no singleton parsing in the misc field.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert token.misc["SpaceAfter"] == set(("No",))


def test_enhanced_deps_parsing(conllu_format: ConlluFormat):
    """
    Test that the enhanced deps field is parsed properly.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	"
        "30	nmod	2:nsubj,noun|4:root	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)

    assert token.deps["2"] == ("nsubj,noun",)
    assert token.deps["4"] == ("root",)


def test_enhanced_deps_parsing_invalid(conllu_format: ConlluFormat):
    """
    Test that an error is thrown when the enhanced deps is invalid.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4	SpaceAfter=No"
    with pytest.raises(ParseError):
        token = conllu_format.parse_token(token_line)


def test_misc_parsing_output(conllu_format: ConlluFormat):
    """
    Test that the misc field is properly output in CoNLL-U format.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4:root	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)

    token.misc["Independent"] = None
    token.misc["SpaceAfter"].add("Yes")

    token.misc["OtherTest"] = set()
    token.misc["OtherTest"].add("X")
    token.misc["OtherTest"].add("Z")
    token.misc["OtherTest"].add("Y")

    expected_output = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	"
        "30	nmod	2:nsubj|4:root	Independent|OtherTest=X,Y,Z|SpaceAfter=No,Yes"
    )
    assert expected_output == conllu_format.serialize_token(token)


def test_del_values(conllu_format: ConlluFormat):
    """
    Test that values and features can be deleted from different token columns.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4:root	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)

    del token.feats["Gender"]
    del token.misc["SpaceAfter"]

    expected = "33	cintre	cintre	NOUN	_	Number=Sing	30	nmod	2:nsubj|4:root	_"

    assert expected == conllu_format.serialize_token(token)


def test_empty_set_format_error(conllu_format: ConlluFormat):
    """
    Test that outputting an empty collection for the values of a column errors.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4:root	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)
    token.feats["Gender"].pop()

    formatted_line = (
        "33	cintre	cintre	NOUN	_	Gender=|Number=Sing	30	nmod	2:nsubj|4:root	SpaceAfter=No"
    )
    conll = conllu_format.serialize_token(token)

    assert conll == formatted_line


# def test_invalid_deps_component_error(conllu_format: Format[Token]):
#    """
#    Test that an error is thrown when all components of a dep value are None.
#    """
#    token_line = (
#        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4:root	SpaceAfter=No"
#    )
#    token = conllu_format.parse_token(token_line)
#
#    token.deps["2"] = [None] + list(token.deps["2"][1:])
#
#    with pytest.raises(FormatError):
#        conllu_format.serialize_token(token)


def test_all_deps_components(conllu_format: ConlluFormat):
    """
    Test that deps can be parsed properly when all items are provided.
    """
    token_line = (
        "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	"
        "30	nmod	2:nsubj:another:and:another|4:root	SpaceAfter=No"
    )
    token = conllu_format.parse_token(token_line)

    assert token.deps["2"] == ("nsubj", "another", "and", "another")


def test_empty_deps(conllu_format: ConlluFormat):
    """
    Test that the deps for a field cannot be empty.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:|4:root	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "33",
        "cintre",
        "cintre",
        "NOUN",
        None,
        {"Gender": {"Fem"}, "Number": {"Sing"}},
        "30",
        "nmod",
        {"2": (), "4": ("root",)},
        {"SpaceAfter": {"No"}},
    )


def test_no_empty_deps(conllu_format: ConlluFormat):
    """
    Test that the deps for a field cannot be empty.
    """
    token_line = "33	cintre	cintre	NOUN	_	Gender=Fem|Number=Sing	30	nmod	2:nsubj|4	SpaceAfter=No"

    with pytest.raises(ParseError):
        token = conllu_format.parse_token(token_line)


def test_feats_keep_case_insensitive_order(conllu_format: ConlluFormat):
    """
    Test that the features are kept sorted via case insensitive attributes.
    """
    token_line = "10	gave	give	VERB	_	gender=Fem|Number=Sing	0	root	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    assert conll == token_line


def test_feats_induce_case_insensitive_order(conllu_format: ConlluFormat):
    """
    Test that case insensitive sorting of feature attributes is induced.
    """
    token_line = "10	gave	give	VERB	_	Number=Sing|gender=Fem	0	root	_	SpaceAfter=No"
    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    formatted_line = "10	gave	give	VERB	_	gender=Fem|Number=Sing	0	root	_	SpaceAfter=No"

    assert conll == formatted_line


def test_deps_sort_order(conllu_format: ConlluFormat):
    """
    Test that the enhanced dependencies order is properly sorted.
    """
    token_line = "10	gave	give	VERB	_	Number=Sing|Gender=Fem	0	root	4:nsubj|2:nmod	SpaceAfter=No"

    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    formatted_line = (
        "10	gave	give	VERB	_	Gender=Fem|Number=Sing	0	root	2:nmod|4:nsubj	SpaceAfter=No"
    )

    assert conll == formatted_line


def test_deps_sort_order_mwt(conllu_format: ConlluFormat):
    """
    Test that the enhanced dependencies order is properly sorted when using a multi-word token.
    """
    token_line = "10	gave	give	VERB	_	Number=Sing|Gender=Fem	0	root	2:nsubj|2-3:nmod	SpaceAfter=No"

    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    formatted_line = (
        "10	gave	give	VERB	_	Gender=Fem|Number=Sing	0	root	2-3:nmod|2:nsubj	SpaceAfter=No"
    )

    assert conll == formatted_line


def test_deps_mwt_stable_round_trip(conllu_format: ConlluFormat):
    """A range must stay before its first token on repeated serialization."""
    deps = "2-3:nmod|2:nsubj|2.1:obj|2.10:dep|10:conj"
    line = f"11\tgave\tgive\tVERB\t_\t_\t0\troot\t{deps}\t_"
    for _ in range(2):
        line = conllu_format.serialize_token(conllu_format.parse_token(line))
        assert line.split("\t")[8] == deps


def test_deps_sort_order_double_digits(conllu_format: ConlluFormat):
    """
    Test that enhanced dependencies are sorted via numeric index and not string.
    """
    token_line = "10	gave	give	VERB	_	Number=Sing|Gender=Fem	0	root	10:nsubj|2:nmod	SpaceAfter=No"

    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    formatted_line = (
        "10	gave	give	VERB	_	Gender=Fem|Number=Sing	0	root	2:nmod|10:nsubj	SpaceAfter=No"
    )

    assert conll == formatted_line


def test_deps_sort_order_decimal(conllu_format: ConlluFormat):
    """
    Test that enhanced dependencies are sorted properly for ranges.
    """
    token_line = (
        "10	gave	give	VERB	_	Number=Sing|Gender=Fem	"
        "0	root	10.2:nsubj|2:nmod|10.1:nsubj	SpaceAfter=No"
    )

    token = conllu_format.parse_token(token_line)
    conll = conllu_format.serialize_token(token)

    formatted_line = (
        "10	gave	give	VERB	_	Gender=Fem|Number=Sing	"
        "0	root	2:nmod|10.1:nsubj|10.2:nsubj	SpaceAfter=No"
    )

    assert conll == formatted_line


def test_empty_node(conllu_format: ConlluFormat):
    """
    Test the construction of an empty node token.
    """
    token_line = "7.1	vie	vie	NOUN	_	Gender=Fem|Number=Sing	4	nmod	_	SpaceAfter=No\n"
    token = conllu_format.parse_token(token_line)

    assert_token_members(
        token,
        "7.1",
        "vie",
        "vie",
        "NOUN",
        None,
        {"Gender": set(("Fem",)), "Number": set(("Sing",))},
        "4",
        "nmod",
        {},
        {"SpaceAfter": set(("No",))},
    )

    assert token.is_empty_node()
