"""Network-free regressions for the portfolio Markdown link checker."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_docs_links import check_links  # noqa: E402


class PortfolioLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()

    def write(self, path: str, body: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")

    def test_valid_links_and_heading_fragments(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#five-minute-review)\n")
        self.write("docs/guide.md", "# Five-minute review\n[home](../README.md)\n")
        self.assertEqual(check_links(self.root), [])

    def test_markdown_source_symlink_outside_checkout_is_rejected_before_read(self) -> None:
        # Files in a checked-out repository can be symbolic links. A source
        # that points outside the checkout must not be parsed or echoed.
        with tempfile.TemporaryDirectory() as external:
            private = Path(external) / "private-report.md"
            private.write_text(
                "[secret-value-in-private-file](nonexistent-private-target.md)\n",
                encoding="utf-8",
            )
            self.write("README.md", "# Public portfolio\n")
            linked = self.root / "docs" / "linked.md"
            try:
                linked.symlink_to(private)
            except (OSError, NotImplementedError) as error:
                self.skipTest(f"Cannot create file symlinks on this platform: {error}")
            messages = check_links(self.root)
            self.assertEqual(len(messages), 1, messages)
            self.assertIn("linked.md", messages[0])
            self.assertIn("Markdown source escapes repository", messages[0])
            self.assertNotIn("secret-value-in-private-file", " ".join(messages))
            self.assertNotIn("nonexistent-private-target.md", " ".join(messages))

    def test_readme_symlink_outside_checkout_is_rejected_without_following(self) -> None:
        with tempfile.TemporaryDirectory() as external:
            private = Path(external) / "outside-readme.md"
            private.write_text("[private](missing-secret.md)\n", encoding="utf-8")
            try:
                (self.root / "README.md").symlink_to(private)
            except (OSError, NotImplementedError) as error:
                self.skipTest(f"Cannot create file symlinks on this platform: {error}")
            problems = check_links(self.root)
            self.assertEqual(len(problems), 1, problems)
            self.assertIn("README.md: Markdown source escapes repository", problems[0])
            self.assertNotIn("missing-secret.md", problems[0])

    def test_markdown_source_symlink_within_checkout_remains_supported(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#verified)\n")
        self.write("docs/source.md", "# Verified\n")
        linked = self.root / "docs" / "guide.md"
        try:
            linked.symlink_to(self.root / "docs" / "source.md")
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Cannot create file symlinks on this platform: {error}")
        self.assertEqual(check_links(self.root), [])

    def test_invalid_utf8_source_does_not_abort_other_documents(self) -> None:
        (self.root / "README.md").write_bytes(b"\xff")
        self.write("docs/guide.md", "[missing](absent.md)\n")
        problems = check_links(self.root)
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("README.md: unreadable UTF-8 Markdown source", problems[0])
        self.assertIn("missing local file", problems[1])

    def test_invalid_utf8_anchor_target_does_not_abort_other_links(self) -> None:
        self.write("README.md", "[broken](invalid.md#heading)\n[missing](absent.md)\n")
        (self.root / "invalid.md").write_bytes(b"\xff")
        problems = check_links(self.root)
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("unreadable UTF-8 Markdown target", problems[0])
        self.assertIn("missing local file", problems[1])

    def test_missing_target_is_an_error(self) -> None:
        self.write("README.md", "[missing](docs/absent.md)\n")
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("missing local file", problems[0])

    def test_nonexistent_heading_is_an_error(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#wrong-heading)\n")
        self.write("docs/guide.md", "# Real heading\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_malformed_external_url_reports_error_and_continues(self) -> None:
        self.write(
            "README.md",
            "[bad](https://[broken)\n"
            "[also missing](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 2)
        self.assertIn("README.md:1:", problems[0])
        self.assertIn("invalid URL", problems[0])
        self.assertIn("https://[broken", problems[0])
        self.assertIn("README.md:2:", problems[1])
        self.assertIn("missing local file", problems[1])

    def test_malformed_reference_target_reports_error(self) -> None:
        self.write(
            "README.md",
            "[broken reference][bad]\n"
            "[bad]: https://[not-a-host]\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("README.md:1:", problems[0])
        self.assertIn("invalid URL", problems[0])

    def test_http_links_require_an_absolute_authority_and_valid_port(self) -> None:
        self.write(
            "README.md",
            "[missing-slashes](https:example.org)\n"
            "[empty-authority](https:///example.org)\n"
            "[bad-port](https://example.org:70000/path)\n"
            "[non-numeric-port](https://example.org:abc/path)\n"
            "[backslash](https://example.org\\unsafe)\n"
            "[good](HTTPS://example.org:443/docs)\n"
            "[missing-local](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 6, problems)
        for problem in problems[:5]:
            self.assertIn("malformed HTTP(S) URL", problem)
        self.assertIn("missing local file", problems[-1])

    def test_http_links_with_embedded_credentials_are_rejected(self) -> None:
        self.write(
            "README.md",
            "[private](https://user:secret@example.org/report)\n"
            "[valid-ipv6](https://[::1]:443/path)\n"
            "[email](mailto:test@example.org)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("credentials in HTTP(S) URL", problems[0])
        self.assertNotIn("secret", problems[0], "CI logs must not echo URL passwords")

    def test_protocol_relative_url_validation_blocks_malformed_and_credential_links(self) -> None:
        self.write(
            "README.md",
            "[good](//example.org/docs)\n"
            "[good-ipv6](//[::1]:443/path)\n"
            "[credentials](//user:secret@example.org/private)\n"
            "[empty-host](///not-a-host)\n"
            "[bad-port](//example.org:70000/docs)\n"
            "[backslash](//example.org\\bad)\n"
            "[missing-local](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 5, problems)
        self.assertIn("credentials in HTTP(S) URL", problems[0])
        self.assertNotIn("secret", " ".join(problems))
        for error in problems[1:4]:
            self.assertIn("malformed HTTP(S) URL", error)
        self.assertIn("missing local file", problems[4])

    def test_invalid_external_authority_does_not_expose_embedded_passwords(self) -> None:
        self.write(
            "README.md",
            "[https](https://user:secret@[broken)\n"
            "[relative](//user:password@[broken)\n"
            "[missing](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 3, problems)
        self.assertIn("invalid URL", problems[0])
        self.assertIn("invalid URL", problems[1])
        self.assertIn("missing local file", problems[2])
        self.assertNotIn("secret", " ".join(problems))
        self.assertNotIn("password", " ".join(problems))
        self.assertIn("redacted external URL", problems[0])

    def test_valid_ipv6_external_url_remains_ignored(self) -> None:
        self.write(
            "README.md",
            "[valid](https://[::1]/path)\n"
            "[with-port](https://[2001:db8::1]:8443/docs)\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_malformed_ipv6_host_variants_are_rejected(self) -> None:
        self.write(
            "README.md",
            "[non-hex](https://[2001:db8::gggg]/path)\n"
            "[trailing-junk](https://[::1]extra/path)\n"
            "[leading-junk](https://prefix[::1]/path)\n"
            "[empty-brackets](https://[]/path)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 4, problems)
        for problem in problems:
            self.assertIn("invalid URL", problem)

    def test_external_links_and_fenced_examples_are_skipped(self) -> None:
        self.write(
            "README.md",
            "[GitHub](https://github.com/rodrix91) [email](mailto:test@example.com)\n"
            "~~~md\n[example](does-not-exist.md)\n~~~\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_unsafe_external_schemes_are_rejected_without_hiding_other_errors(self) -> None:
        # These schemes previously bypassed the local-file checks as if
        # every explicit URL scheme represented a safe external hyperlink.
        self.write(
            "README.md",
            "[script](javascript:alert%281%29)\n"
            "[embedded](data:text/html,unsafe)\n"
            "[local](file:///tmp/private.txt)\n"
            "[legacy](VbScRiPt:example)\n"
            "[safe](https://example.org/docs)\n"
            "[email](mailto:hello@example.org)\n"
            "[missing](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 5)
        for scheme in ("javascript", "data", "file", "vbscript"):
            self.assertTrue(
                any(f"unsafe URL scheme '{scheme}'" in problem for problem in problems),
                (scheme, problems),
            )
        self.assertTrue(any("missing local file" in problem for problem in problems))

    def test_inline_code_cannot_create_links_by_joining_separate_tokens(self) -> None:
        # The literal code spans between labels and delimiters are not links.
        self.write(
            "README.md",
            "[Guide]`example`(docs/not-a-link.md)\n"
            "[Review]`sample`[missing]\n"
            "[real missing](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("docs/absent.md", problems[0])
        self.assertIn("missing local file", problems[0])

    def test_code_fence_with_info_suffix_inside_is_not_closed(self) -> None:
        self.write(
            "README.md",
            "```text\n```python\n[example](missing.md)\n```\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_indented_code_examples_are_not_local_links(self) -> None:
        self.write(
            "README.md",
            "    [example](missing.md)\n"
            "    [Reference][hidden]\n"
            "    [hidden]: also-missing.md\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_blank_line_and_tab_indentation_preserve_visible_navigation(self) -> None:
        self.write(
            "README.md",
            "Paragraph\n\n"
            "\t[hidden](missing.md)\n"
            " \t[also-hidden](also-missing.md)\n\n"
            "[guide](docs/guide.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_indented_html_comment_opener_cannot_hide_real_broken_link(self) -> None:
        self.write(
            "README.md",
            "    <!-- literal example, not a real comment\n"
            "[broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_indented_fence_marker_is_not_a_real_fence(self) -> None:
        self.write(
            "README.md",
            "    ```markdown\n"
            "[broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_indentation_cannot_interrupt_a_visible_paragraph(self) -> None:
        self.write(
            "README.md",
            "Read this first.\n"
            "    [broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_indented_fence_marker_does_not_hide_real_broken_links(self) -> None:
        # Four spaces introduce indented code, not a fenced code block.
        self.write("README.md", "    ```\n\n[broken](docs/missing.md)\n")
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_fence_with_trailing_text_does_not_create_heading_anchor(self) -> None:
        self.write("README.md", "[section](docs/guide.md#not-a-heading)\n")
        self.write(
            "docs/guide.md",
            "~~~markdown\n~~~not-a-closer\n# Not a heading\n~~~\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("unknown Markdown heading", problems[0])

    def test_valid_longer_closing_fence_and_trailing_spaces(self) -> None:
        self.write(
            "README.md",
            "````python\n[example](missing.md)\n`````   \n"
            "[guide](docs/guide.md#real-heading)\n",
        )
        self.write("docs/guide.md", "# Real heading\n")
        self.assertEqual(check_links(self.root), [])

    def test_inline_links_with_quoted_titles_and_fragments(self) -> None:
        self.write(
            "README.md",
            "[double](docs/guide.md \"Open the guide\")\n"
            "[single](docs/guide.md#intro 'Jump to intro')\n"
            "[website](https://github.com/rodrix91 \"Profile\")\n",
        )
        self.write("docs/guide.md", "# Intro\n")
        self.assertEqual(check_links(self.root), [])

    def test_angle_bracket_destination_with_spaces_and_title(self) -> None:
        self.write(
            "README.md",
            "[report](<docs/data quality.md> \"Data report\")\n",
        )
        self.write("docs/data quality.md", "# Data quality\n")
        self.assertEqual(check_links(self.root), [])

    def test_titled_link_to_missing_file_is_still_rejected(self) -> None:
        self.write("README.md", "[missing](docs/absent.md \"Missing report\")\n")
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_titled_link_to_missing_anchor_is_still_rejected(self) -> None:
        self.write("README.md", "[missing](docs/guide.md#absent 'Jump')\n")
        self.write("docs/guide.md", "# Present\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_titled_parent_traversal_is_still_rejected(self) -> None:
        self.write("README.md", "[outside](../../private.md \"Private\")\n")
        self.assertIn("path escapes repository", check_links(self.root)[0])

    def test_balanced_parentheses_in_local_link_destinations(self) -> None:
        self.write(
            "README.md",
            "[guide](docs/guide(v2).md)\n"
            "[nested](docs/report(quarter(4)).md)\n",
        )
        self.write("docs/guide(v2).md", "# Guide\n")
        self.write("docs/report(quarter(4)).md", "# Report\n")
        self.assertEqual(check_links(self.root), [])

    def test_angle_destination_with_unbalanced_open_parenthesis(self) -> None:
        self.write("README.md", "[guide](<docs/report(2026.md>)\n")
        self.write("docs/report(2026.md", "# Report\n")
        self.assertEqual(check_links(self.root), [])

    def test_missing_angle_destination_with_unbalanced_parenthesis_is_detected(self) -> None:
        self.write("README.md", "[missing](<docs/absent(2026.md>)\n")
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_angle_destination_with_unbalanced_close_parenthesis(self) -> None:
        self.write("README.md", "[guide](<docs/report)2026.md>)\n")
        self.write("docs/report)2026.md", "# Report\n")
        self.assertEqual(check_links(self.root), [])

    def test_angle_destination_with_parentheses_and_quoted_title(self) -> None:
        self.write("README.md", '[guide](<docs/report(2026.md> "Read (now)")\n')
        self.write("docs/report(2026.md", "# Report\n")
        self.assertEqual(check_links(self.root), [])

    def test_heading_link_with_unbalanced_angle_destination(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#next-release)\n")
        self.write("docs/guide.md", "# [Next release](<report)2026.md>)\n")
        self.write("docs/report)2026.md", "# Report\n")
        self.assertEqual(check_links(self.root), [])

    def test_quoted_title_with_parentheses_does_not_end_link(self) -> None:
        self.write("README.md", '[guide](docs/guide.md "Read (now)")\n')
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_missing_parenthesized_file_is_still_rejected(self) -> None:
        self.write("README.md", "[missing](docs/absent(v2).md)\n")
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_parenthesized_traversal_still_fails_closed(self) -> None:
        self.write("README.md", "[outside](../../outside(v2).md)\n")
        self.assertIn("path escapes repository", check_links(self.root)[0])

    def test_escaped_parenthesis_in_local_filename(self) -> None:
        self.write("README.md", r"[guide](docs/guide\(v2\).md)" + "\n")
        self.write("docs/guide(v2).md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_relative_parent_traversal_is_rejected(self) -> None:
        self.write("README.md", "[outside](../../secrets.txt)\n")
        self.assertIn("path escapes repository", check_links(self.root)[0])

    def test_percent_encoded_name_resolves(self) -> None:
        self.write("README.md", "[guide](docs/data%20quality.md)\n")
        self.write("docs/data quality.md", "# Data quality\n")
        self.assertEqual(check_links(self.root), [])

    def test_encoded_nul_and_controls_report_errors_without_stopping_checks(self) -> None:
        self.write(
            "README.md",
            "[nul](docs/%00hidden.md)\n"
            "[tab](docs/%09hidden.md)\n"
            "[delete](docs/%7Fhidden.md)\n"
            "[missing](docs/absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 4, problems)
        for position, problem in enumerate(problems[:3], 1):
            self.assertIn(f"README.md:{position}:", problem)
            self.assertIn("control character in local path", problem)
        self.assertIn("missing local file", problems[3])

    def test_malformed_percent_encoded_utf8_cannot_alias_existing_file_or_anchor(self) -> None:
        self.write(
            "README.md",
            "[bad path](docs/%FF.md)\n"
            "[bad anchor](docs/guide.md#%E0%80%AF)\n"
            "[missing](docs/absent.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        problems = check_links(self.root)
        self.assertEqual(len(problems), 3, problems)
        self.assertIn("invalid UTF-8 in local URL", problems[0])
        self.assertIn("invalid UTF-8 in local URL", problems[1])
        self.assertIn("missing local file", problems[2])

    def test_valid_encoded_unicode_filenames_and_anchors_remain_supported(self) -> None:
        self.write(
            "README.md",
            "[guía](docs/gu%C3%ADa.md#introducci%C3%B3n)\n"
            "[spaces](docs/data%20quality.md)\n",
        )
        self.write("docs/guía.md", "# Introducción\n")
        self.write("docs/data quality.md", "# Data quality\n")
        self.assertEqual(check_links(self.root), [])

    def test_heading_link_with_parenthesized_filename_uses_label_slug(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#release-notes)\n")
        self.write("docs/guide.md", "# [Release notes](guide(v2).md)\n")
        self.write("docs/guide(v2).md", "# Release\n")
        self.assertEqual(check_links(self.root), [])

    def test_heading_link_with_nested_parentheses_and_title(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#next-release)\n")
        self.write(
            "docs/guide.md",
            '# [Next release](notes(v2(beta)).md "Notes (reviewed)")\n',
        )
        self.write("docs/notes(v2(beta)).md", "# Notes\n")
        self.assertEqual(check_links(self.root), [])

    def test_multiple_linked_labels_in_same_heading(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#part-a-and-part-b)\n")
        self.write(
            "docs/guide.md",
            "# [Part A](a(v2).md) and [Part B](b(v3).md)\n",
        )
        self.write("docs/a(v2).md", "# Part A\n")
        self.write("docs/b(v3).md", "# Part B\n")
        self.assertEqual(check_links(self.root), [])

    def test_unrelated_heading_fragment_still_fails(self) -> None:
        self.write("README.md", "[broken](docs/guide.md#release-notes-v2)\n")
        self.write("docs/guide.md", "# [Release notes](guide(v2).md)\n")
        self.write("docs/guide(v2).md", "# Release\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_german_sharp_s_slug_remains_unicode(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#straße)\n")
        self.write("docs/guide.md", "# Straße\n")
        self.assertEqual(check_links(self.root), [])

    def test_casefold_expansion_is_not_accepted_as_a_heading_anchor(self) -> None:
        self.write("README.md", "[wrong](docs/guide.md#strasse)\n")
        self.write("docs/guide.md", "# Straße\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_capital_sharp_s_lowers_without_expansion(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#großes-update)\n")
        self.write("docs/guide.md", "# GROẞES UPDATE\n")
        self.assertEqual(check_links(self.root), [])

    def test_greek_capital_sigma_does_not_become_final_sigma(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#οσ)\n")
        self.write("docs/guide.md", "# ΟΣ\n")
        self.assertEqual(check_links(self.root), [])

    def test_wrong_greek_final_sigma_fragment_is_rejected(self) -> None:
        self.write("README.md", "[wrong](docs/guide.md#ος)\n")
        self.write("docs/guide.md", "# ΟΣ\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_literal_greek_final_sigma_remains_distinct(self) -> None:
        self.write("README.md", "[guide](docs/guide.md#ος)\n")
        self.write("docs/guide.md", "# ος\n")
        self.assertEqual(check_links(self.root), [])

    def test_duplicate_heading_slugs_are_numbered(self) -> None:
        self.write("README.md", "[two](docs/guide.md#hello-1)\n")
        self.write("docs/guide.md", "# Hello\n# Hello\n")
        self.assertEqual(check_links(self.root), [])

    def test_literal_heading_collides_with_generated_duplicate_slug(self) -> None:
        self.write(
            "README.md",
            "[first](docs/guide.md#guide)\n"
            "[second](docs/guide.md#guide-1)\n"
            "[third](docs/guide.md#guide-1-1)\n",
        )
        self.write("docs/guide.md", "# Guide\n# Guide\n# Guide-1\n")
        self.assertEqual(check_links(self.root), [])

    def test_duplicate_heading_skips_existing_literal_numbered_slug(self) -> None:
        self.write("README.md", "[third](docs/guide.md#results-2)\n")
        self.write("docs/guide.md", "# Results\n# Results-1\n# Results\n")
        self.assertEqual(check_links(self.root), [])

    def test_repeated_collision_suffix_increments_without_reusing_slug(self) -> None:
        self.write("README.md", "[fourth](docs/guide.md#guide-1-2)\n")
        self.write("docs/guide.md", "# Guide\n# Guide\n# Guide-1\n# Guide-1\n")
        self.assertEqual(check_links(self.root), [])

    def test_nonexistent_slug_after_collision_is_still_rejected(self) -> None:
        self.write("README.md", "[wrong](docs/guide.md#guide-2)\n")
        self.write("docs/guide.md", "# Guide\n# Guide\n# Guide-1\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_heading_inline_code_link_syntax_keeps_literal_destination(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#use-filemd)\n")
        self.write("docs/guide.md", "# Use \x60[file](.md)\x60\n")
        self.assertEqual(check_links(self.root), [])

    def test_heading_inline_code_reference_syntax_keeps_literal_suffix(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#read-guidemanual)\n")
        self.write("docs/guide.md", "# Read \x60[Guide][manual]\x60\n")
        self.assertEqual(check_links(self.root), [])

    def test_heading_mixed_real_link_and_inline_code(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#build-rawcode)\n")
        self.write(
            "docs/guide.md",
            "# [Build](../README.md) \x60[raw](code)\x60\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_heading_multiple_backticks_keep_literal_link_text(self) -> None:
        self.write("README.md", "[heading](docs/guide.md#run-datav2)\n")
        self.write("docs/guide.md", "# Run \x60\x60[data](v2)\x60\x60\n")
        self.assertEqual(check_links(self.root), [])

    def test_wrong_fragment_from_code_link_is_still_rejected(self) -> None:
        self.write("README.md", "[wrong](docs/guide.md#use-file)\n")
        self.write("docs/guide.md", "# Use \x60[file](.md)\x60\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_reference_heading_uses_visible_label_for_anchor(self) -> None:
        self.write("README.md", "[review](docs/guide.md#review-guide)\n")
        self.write(
            "docs/guide.md",
            "# [Review guide][manual]\n"
            "[manual]: ../README.md\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_collapsed_reference_heading_uses_label_for_anchor(self) -> None:
        self.write("README.md", "[review](docs/guide.md#overview)\n")
        self.write(
            "docs/guide.md",
            "# [Overview][]\n"
            "[Overview]: ../README.md\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_mixed_inline_and_reference_heading_links(self) -> None:
        self.write("README.md", "[section](docs/guide.md#build-and-review)\n")
        self.write(
            "docs/guide.md",
            "# [Build](../README.md) and [Review][manual]\n"
            "[manual]: ../README.md\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_reference_heading_rejects_nonexistent_fragment(self) -> None:
        self.write("README.md", "[wrong](docs/guide.md#guide-manual)\n")
        self.write(
            "docs/guide.md",
            "# [Guide][manual]\n"
            "[manual]: ../README.md\n",
        )
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_reference_heading_still_rejects_undefined_target(self) -> None:
        self.write("README.md", "[review](docs/guide.md#review-guide)\n")
        self.write("docs/guide.md", "# [Review guide][undefined]\n")
        self.assertIn("undefined reference", check_links(self.root)[0])

    def test_reference_links_and_collapsed_links_resolve(self) -> None:
        self.write(
            "README.md",
            "[Reviewer guide][PORTFOLIO GUIDE]\n"
            "[Manual][]\n"
            "[PORTFOLIO   GUIDE]: docs/guide.md#five-minute-review\n"
            "[Manual]: <docs/guide.md>\n",
        )
        self.write("docs/guide.md", "# Five-minute review\n")
        self.assertEqual(check_links(self.root), [])

    def test_reference_to_missing_file_is_rejected(self) -> None:
        self.write("README.md", "[Guide][ref]\n[ref]: docs/missing.md\n")
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_reference_to_missing_heading_is_rejected(self) -> None:
        self.write("README.md", "[Guide][ref]\n[ref]: docs/guide.md#missing\n")
        self.write("docs/guide.md", "# Present\n")
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_undefined_reference_fails_closed(self) -> None:
        self.write("README.md", "[Guide][undocumented]\n")
        self.assertIn("undefined reference", check_links(self.root)[0])

    def test_duplicate_definitions_do_not_silently_override(self) -> None:
        self.write(
            "README.md",
            "[Guide][ref]\n[Ref]: docs/guide.md\n[ref]: docs/other.md\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertIn("duplicate reference", check_links(self.root)[0])

    def test_inline_code_examples_are_not_links(self) -> None:
        self.write(
            "README.md",
            "Use "+chr(96)+"[x][undefined]"+chr(96)+" or "+chr(96)+"[z](missing.md)"+chr(96)+" in documentation.\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_escaped_backticks_do_not_hide_real_broken_link(self) -> None:
        self.write(
            "README.md",
            "The literal \\" + chr(96) + " is not code: "
            "[broken](docs/missing.md) \\" + chr(96) + "\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_escaped_backtick_before_real_code_still_checks_visible_links(self) -> None:
        tick = chr(96)
        self.write(
            "README.md",
            "Literal \\" + tick + " and real " + tick
            + "[hidden](missing.md)" + tick + " [visible](absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("absent.md", problems[0])

    def test_even_backslashes_allow_real_inline_code(self) -> None:
        tick = chr(96)
        self.write(
            "README.md",
            "\\\\" + tick + "[hidden](missing.md)" + tick + "\n",
        )
        self.assertEqual(check_links(self.root), [])

    def test_escaped_backtick_does_not_protect_html_comment_opener(self) -> None:
        self.write(
            "README.md",
            "\\" + chr(96) + " <!-- ignored [hidden](missing.md) --> "
            "[broken](absent.md)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("absent.md", problems[0])


    def test_html_comment_hides_links_without_hiding_visible_neighbors(self) -> None:
        self.write(
            "README.md",
            "[first](docs/guide.md) <!-- [hidden](missing.md) --> "
            "[second](docs/guide.md#intro)\n",
        )
        self.write("docs/guide.md", "# Intro\n")
        self.assertEqual(check_links(self.root), [])

    def test_multiline_html_comments_hide_links_and_definitions(self) -> None:
        self.write(
            "README.md",
            "<!--\n[broken](missing.md)\n"
            "[hidden]: missing.md\n-->\n"
            "[guide](docs/guide.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_commented_fence_cannot_hide_broken_visible_link(self) -> None:
        self.write(
            "README.md",
            "<!--\n" + chr(96) * 3 + "python\n-->\n"
            "[broken](docs/missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_commented_heading_cannot_create_valid_anchor(self) -> None:
        self.write("README.md", "[missing](docs/guide.md#hidden-heading)\n")
        self.write(
            "docs/guide.md",
            "<!-- # Hidden heading -->\n# Real heading\n",
        )
        self.assertIn("unknown Markdown heading", check_links(self.root)[0])

    def test_comment_marker_in_fenced_example_does_not_leak_out(self) -> None:
        self.write(
            "README.md",
            chr(96) * 3 + "md\n<!-- an unclosed example\n"
            + chr(96) * 3 + "\n[guide](docs/guide.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_inline_code_comment_opener_does_not_hide_following_links(self) -> None:
        self.write(
            "README.md",
            "The literal " + chr(96) + "<!--" + chr(96)
            + " is not a comment. [broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_escaped_html_opener_keeps_following_broken_link_visible(self) -> None:
        self.write(
            "README.md",
            "\\<!-- literal markup [broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])

    def test_even_backslashes_still_allow_real_html_comment(self) -> None:
        self.write(
            "README.md",
            "\\\\<!-- [hidden](missing.md) --> [guide](docs/guide.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_escaped_opener_before_real_comment(self) -> None:
        self.write(
            "README.md",
            "\\<!-- literal <!-- [hidden](missing.md) --> "
            "[guide](docs/guide.md)\n",
        )
        self.write("docs/guide.md", "# Guide\n")
        self.assertEqual(check_links(self.root), [])

    def test_visible_link_after_multiline_comment_is_still_checked(self) -> None:
        self.write(
            "README.md",
            "<!-- ignored\nstill ignored --> [broken](missing.md)\n",
        )
        self.assertIn("missing local file", check_links(self.root)[0])


    def test_unrecognized_uri_schemes_are_not_treated_as_safe_external_links(self) -> None:
        self.write(
            "README.md",
            "[ftp](ftp://example.org/file)\n"
            "[blob](blob:https://example.org/item)\n"
            "[editor](vscode://file/path)\n"
            "[ssh](ssh://user:private-token@example.org/repo)\n"
            "[missing](docs/absent.md)\n"
            "[email](mailto:hello@example.org)\n"
            "[telephone](tel:+12025550123)\n"
            "[web](https://example.org/docs)\n",
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 5, problems)
        for scheme, problem in zip(("ftp", "blob", "vscode", "ssh"), problems[:4], strict=True):
            self.assertIn(f"unsupported URL scheme '{scheme}'", problem)
        self.assertIn("missing local file", problems[-1])
        self.assertNotIn("private-token", " ".join(problems))

    def test_unknown_schemes_are_blocked_in_reference_and_html_links(self) -> None:
        self.write(
            "README.md",
            "[download][remote]\n"
            "[remote]: sftp://user:private-key@example.org/report\n"
            '<a href="smb://user:private-key@example.org/share">remote</a>\n'
            '<img src="webcal://example.org/calendar" alt="calendar">\n',
        )
        problems = check_links(self.root)
        self.assertEqual(len(problems), 3, problems)
        for scheme, problem in zip(("sftp", "smb", "webcal"), problems, strict=True):
            self.assertIn(f"unsupported URL scheme '{scheme}'", problem)
        self.assertNotIn("private-key", " ".join(problems))


if __name__ == "__main__":
    unittest.main()
