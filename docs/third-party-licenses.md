# Third-Party Licenses

ESSA is distributed under the GNU GPL v3 or later license (see [LICENSE](../LICENSE)).

The repository does not include third-party frontend assets such as CSS, JavaScript, fonts, or icons. Third-party Python packages are installed separately from PyPI. Each package is distributed under its own license.

| Dependency | License | Notes |
|---|---|---|
| ttkbootstrap 2.2.7 | MIT AND (Apache-2.0 OR BSD-2-Clause) | GUI theming |
| requests | Apache-2.0 | HTTP communication with E-klase |
| beautifulsoup4 | MIT | HTML parsing |
| XlsxWriter | BSD-2-Clause | Excel export |
| tqdm | MPL-2.0 AND MIT | Console progress bars |
| sqlcipher3 0.6.5 | zlib/libpng (bundles SQLCipher 4.20.0, BSD-style license) | Database encryption. The Windows wheel includes the native SQLCipher engine. |

The license identifiers in the table come from the package metadata of the installed versions. Each package includes its full license text, provided by its respective authors.