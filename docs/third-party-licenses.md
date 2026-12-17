# Third-Party Licenses

ESSA is licensed under the GNU GPL v3 or later (see [LICENSE](../LICENSE)).

The repository itself does not bundle any third-party frontend assets (no third-party CSS, JavaScript, font, or icon assets are distributed with the project). The application's third-party Python dependencies are installed separately from PyPI and are covered by their own licenses:

| Dependency | License | Notes |
|---|---|---|
| ttkbootstrap 2.2.7 | MIT AND (Apache-2.0 OR BSD-2-Clause) | GUI theming |
| requests | Apache-2.0 | HTTP communication with E-klase |
| beautifulsoup4 | MIT | HTML parsing |
| XlsxWriter | BSD-2-Clause | Excel export |
| tqdm | MPL-2.0 AND MIT | Console progress bars |
| sqlcipher3 0.6.5 | zlib/libpng (bundles SQLCipher 4.20.0, BSD-style license) | Database encryption; the Windows wheel bundles the native SQLCipher engine |

License identifiers above were taken from the package metadata of the installed versions. The full license texts are distributed with each package by its respective authors.
