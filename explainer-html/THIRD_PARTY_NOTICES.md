# Third-party notices

Original Explainer HTML code: [MIT](LICENSE), copyright 2026 Napat.

| Component | Version / source | License |
| --- | --- | --- |
| Archify | 3.3.5, commit 9045d28304f325409b5170198633bb653fc203b9, [upstream](https://github.com/tt-a1i/archify) | [Apache-2.0](vendor/archify/LICENSE), [NOTICE](vendor/archify/NOTICE), [historical MIT](vendor/archify/LICENSE-MIT), [third-party notices](vendor/archify/THIRD_PARTY_NOTICES.md) |
| yaml | 2.9.1, bundled | [ISC](vendor/licenses/yaml.txt) |
| marked | 18.4.1, bundled | [MIT](vendor/licenses/marked.txt) |
| parse5 | 8.1.1, bundled | [MIT](vendor/licenses/parse5.txt) |
| entities | 9.0.0, transitive parse5 dependency | [BSD-2-Clause](vendor/licenses/entities.txt) |

Archify files are an unmodified subset of the [3.3.5 release](https://github.com/tt-a1i/archify/releases/tag/v3.3.5), including the [JetBrains Mono license](vendor/archify/assets/JetBrainsMono-OFL.txt), [parse5](vendor/archify/story/vendor/parse5-LICENSE.txt) and [entities](vendor/archify/story/vendor/entities-LICENSE.txt) notices. The adapter drops renderer card styles in favor of the verified page stylesheet. The adapter extracts SVG and applies original namespace/page/interaction logic. No Dagre runtime or answer-me-with-html code, styles, templates, assets or tests are included.

esbuild and Playwright are development tools, not runtime requirements. Generated HTML contains page runtime and rendered SVG, not npm packages or browser binaries.
