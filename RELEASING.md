# Releasing

The Python (`slackblocks` on PyPI), TypeScript
(`@nicklambourne/slackblocks` on npm), Go
(`github.com/nicklambourne/slackblocks/go/v4`), Java
(`io.github.nicklambourne:slackblocks` on Maven Central), C# (`Slackblocks` on NuGet), Ruby (`slackblocks` on RubyGems), Rust (`slackblocks` on crates.io), PHP (`nicklambourne/slackblocks` on Packagist), Elixir (`slackblocks` on Hex), and Haskell (`slackblocks` on Hackage)
packages are released together and always carry the same version
number.

**Release 4.0.2 is published.** The [coordinated release](https://github.com/nicklambourne/slackblocks/actions/runs/49116993522)
verified all ten publishers and public installs from commit
`780e2a717bdd5eb695772f940b31a9db7056e708`. Recovery tests use this
version and commit as their public verification baseline.

4.0.2 combines the changes since 4.0.0 under shared contract 1.10.0.
Version 4.0.1 was never published.
See the [migration guide](docs/docs/usage/migration.mdx#upgrading-to-402)
for rich-text additions, expanded surfaces and sparse table serialization.
The frozen 4.0.0 docs come from release commit
`6f6c3dda1d6e1686b9066785a3481362ad00cc17`. The snapshot manifest records
the source and file hashes.

**Release 4.0.0 is authorized for publication.** The maintainer approved preparation and coordinated publication on 14 November 2026. It ships numeric plain-table cells, sparse column settings and table text validation in all ten languages under spec 1.6.0. Rust getter and Haskell field types change, and Go moves to `/v4`; see the 4.0.0 migration guide. The outgoing 3.2.0 docs are frozen from release commit `bf9eac6f89bf60f70893f8664c520a20e160d1aa`, with provenance and file hashes in `docs/release-snapshots/3.2.0.json`. Runtime floors and registry prerequisites remain unchanged. Publication is complete only after all ten publishers and public registry checks succeed.

**Release 3.2.0 is authorized for publication.** It adds
layout blocks across all ten implementations under spec 1.5.0. The outgoing
3.1.0 docs are frozen from pre-layout source, with provenance and file hashes in
`docs/release-snapshots/3.1.0.json`. Supported runtime floors and existing
publication prerequisites remain unchanged. The maintainer approved merging the
train and coordinated publication on 31 October 2026. Publication is complete
only after all ten publishers and their registry checks succeed.

**Release 3.1.0 is authorized for publication.** It adds Haskell as the tenth
language. The 3.0.0 nine-language documentation is frozen with source/file hashes
in `docs/release-snapshots/3.0.0.json`. Haskell activation is enabled with verified
uploader `nicklambourne`; the protected coordinator still authenticates the token
and checks all registry prerequisites before creating any tags. Publication is
complete only after all ten publishers and their registry checks succeed.

**Release 3.0.0** ships the corrected number-input bound API, Go `/v3`
module and native Slackbot button prompt fields in all nine languages while
preserving supported runtime minimums. The outgoing nine-language
2.8.0 docs are frozen from its release tag, with file hashes recorded in
`docs/release-snapshots/2.8.0.json`.

**Release 2.8.0** adds Elixir as the ninth language. Publication is enabled in
`elixir/release.json` with the confirmed Hex owner `nicklambourne`. The coordinator
checks authenticated Hex readiness before creating any tags. The outgoing
eight-language 2.7.0 docs are frozen, with source/file hashes in
`docs/release-snapshots/2.7.0.json`. The missing NuGet 2.7.0 publication was
recovered on 18 October 2026 using the corrected trusted-publishing policy;
all eight previous implementations are publicly available at 2.7.0.

The recommended entry point is the **Coordinated Release** workflow in GitHub
Actions. Run it from `master` with one `X.Y.Z` input; it validates the shared
version and changelogs, creates all ten annotated tags in one atomic push,
dispatches each publisher at its tag, and waits for all ten runs.

When adding another language package, complete the
[new language implementation workflow](docs/docs/contributing/adding-a-language.mdx) before
activating its publisher. That guide covers registry bootstrap, dry-run checks,
coordinator integration and documentation history alongside implementation parity.

## Tag scheme

Releases are triggered by pushing tags:

| Tag | Workflow | Publishes |
|---|---|---|
| `python/vX.Y.Z` | [`.github/workflows/publish.yml`](.github/workflows/publish.yml) | `slackblocks` to PyPI |
| `ts/vX.Y.Z` | [`.github/workflows/publish-npm.yml`](.github/workflows/publish-npm.yml) | `@nicklambourne/slackblocks` to npm |
| `go/vX.Y.Z` | [`.github/workflows/publish-go.yml`](.github/workflows/publish-go.yml) | `github.com/nicklambourne/slackblocks/go/v4` to the Go module ecosystem |
| `java/vX.Y.Z` | [`.github/workflows/publish-java.yml`](.github/workflows/publish-java.yml) | `io.github.nicklambourne:slackblocks` to Maven Central |
| `csharp/vX.Y.Z` | [`.github/workflows/publish-nuget.yml`](.github/workflows/publish-nuget.yml) | `Slackblocks` to NuGet |
| `ruby/vX.Y.Z` | [`.github/workflows/publish-rubygems.yml`](.github/workflows/publish-rubygems.yml) | `slackblocks` to RubyGems |
| `rust/vX.Y.Z` | [`.github/workflows/publish-crates.yml`](.github/workflows/publish-crates.yml) | `slackblocks` to crates.io |
| `php/vX.Y.Z` | [`.github/workflows/publish-packagist.yml`](.github/workflows/publish-packagist.yml) | PHP-only release ZIP and monorepo `vX.Y.Z` tag, indexed by Packagist |
| `elixir/vX.Y.Z` | [`.github/workflows/publish-hex.yml`](.github/workflows/publish-hex.yml) | `slackblocks` to Hex, HexDocs, verified registry consumers and GitHub assets |

| `haskell/vX.Y.Z` | [`.github/workflows/publish-hackage.yml`](.github/workflows/publish-hackage.yml) | Tested Cabal source archive, native Haddock, registry consumers and GitHub assets |

The PHP publisher creates an additional annotated `vX.Y.Z` tag at the same
monorepo commit, after its downloadable archive is public. Composer recognizes
this conventional version tag; it ignores `php/vX.Y.Z`. Plain `v*` tags do not
trigger Actions workflows. Older pre-monorepo tags without a root
`composer.json` are ignored by Packagist.

The ten publisher workflows also accept a manual dispatch at an existing,
matching language tag. The coordinator uses those entry points so each job
retains its registry-specific publisher workflow identity.

The coordinator verifies that `python/pyproject.toml`,
`typescript/package.json`, `java/pom.xml`,
`csharp/src/Slackblocks/Slackblocks.csproj`,
`ruby/lib/slackblocks/version.rb`, `rust/Cargo.toml`, and
`php/src/Version.php`, `elixir/mix.exs`, and `haskell/slackblocks.cabal` agree (nine stored versions; Go is tag-derived). The shared guard
also verifies the Python, Ruby, Cargo and PHP integration lockfiles, Elixir/Erlang consumer requirements, shared spec version and empty skip list, Go major module path, all ten
changelogs, clean checkout, master ancestry and the complete annotated tag set.
Every publisher calls `.github/scripts/verify-release.py`; Ruby’s historical
`ruby/bin/verify-release` command delegates to the same guard. Provider-specific
installed-package checks remain in their workflows.

## One-time setup

These must be in place before the workflows can publish:

1. **GitHub environments** — create `pypi`, `npm`, `maven-central`, `nuget`, `rubygems`, `crates-io`, `packagist`, `hex`, and `hackage`
   environments in the repository settings (Settings → Environments). The
   publish jobs run inside them; add required reviewers there if you want
   manual approval before publishing.
2. **PyPI trusted publisher** — on PyPI, add a trusted publisher for the
   `slackblocks` project pointing at this repository with workflow
   `publish.yml` and environment `pypi`. No API token is needed after that;
   `uv publish` authenticates via OIDC.
3. **npm first-publish bootstrap** — npm trusted publishing can only be
   configured on a package that already exists, so the very first publish of
   `@nicklambourne/slackblocks` must use a token:
   1. Create a granular npm access token allowed to publish new packages under
      the `@nicklambourne` scope.
   2. Add it as the repository (or `npm` environment) secret `NPM_TOKEN`.
   3. Push the `ts/v*` tag. The workflow detects `NPM_TOKEN` and publishes
      with token authentication (still with `--provenance`).
   4. Once the package exists on npm, configure trusted publishing on
      npmjs.com (package Settings → Trusted publisher: this repository,
      workflow `publish-npm.yml`, environment `npm`), then **delete the
      `NPM_TOKEN` secret**. Subsequent publishes use OIDC automatically; the
      token path only runs while the secret is present.
4. **Go requires no registry credentials** — Go modules are published by
   pushing the correctly prefixed repository tag. Because the module lives in
   the `go/` subdirectory and declares the `/v4` module path, its tags must use
   the exact form `go/vX.Y.Z`. The workflow verifies the module and creates the
   corresponding GitHub Release; consumers and the public Go proxy resolve it
   directly from the repository.
5. **Maven Central namespace, credentials, and signing**
   1. Sign in to the [Central Portal](https://central.sonatype.com) with the
      `nicklambourne` GitHub account.
   2. Open **Namespaces** and add `io.github.nicklambourne`. The portal shows a
      verification key. Create a temporary **public** repository named exactly
      that key under `github.com/nicklambourne`, return to the portal, and
      select **Verify Namespace**. Delete the temporary repository once the
      namespace shows as verified. The first publish fails until this is done.
   3. Open **View Account** → **Generate User Token**. Store the token's
      username and password as `MAVEN_CENTRAL_USERNAME` and
      `MAVEN_CENTRAL_TOKEN` in the `maven-central` environment.
   4. Create a dedicated release signing key with an expiry, and note its key ID
      and expiry date in this file:

      ```sh
      gpg --quick-gen-key "slackblocks release signing <maintainer-email>" rsa4096 sign 2y
      gpg --list-secret-keys --keyid-format long
      gpg --keyserver hkps://keyserver.ubuntu.com --send-keys <KEY_ID>
      gpg --keyserver hkps://keys.openpgp.org --send-keys <KEY_ID>
      gpg --armor --export-secret-keys <KEY_ID>
      ```

      The current key is `16B380B037C8DC16` (fingerprint
      `3897 1573 4B85 1218 2C42  B197 16B3 80B0 37C8 DC16`), created
      2026-09-15 and expiring 2028-09-14. Extend it with
      `gpg --quick-set-expire 16B380B037C8DC16 2y` before then, and publish it
      to both keyservers again.

      keys.openpgp.org emails a confirmation link before it serves the key.
      Central fetches public keys from these servers to verify signatures, so
      publish before the first release and again after extending the expiry.
   5. Store the armored private key as `MAVEN_GPG_PRIVATE_KEY` and its
      passphrase as `MAVEN_GPG_PASSPHRASE` in the `maven-central` environment.

   The Java publisher signs the POM and all three JARs, uploads the bundle, and
   waits until Central has **validated** it. `java/pom.xml` sets
   `autoPublish` to `true`, so a validated bundle publishes without further
   action; the first Java release, 2.3.0, was published by hand. Java CI's
   **Signed Maven Central bundle** job signs a dry-run bundle with a throwaway
   key on every relevant pull request, so signing problems surface before a
   release.
6. **NuGet account and trusted publishing**
   1. Sign in to [nuget.org](https://www.nuget.org) as `nicklambourne` with
      two-factor authentication enabled.
   2. Under **Trusted Publishing**, add a policy for repository owner
      `nicklambourne`, repository `slackblocks`, workflow file
      `publish-nuget.yml`, and environment `nuget`. Use the exact package glob
      `Slackblocks` and allow publishing new versions of existing packages.
   3. Set the repository (or `nuget` environment) variable `NUGET_USER` to the
      nuget.org username. `NuGet/login` exchanges the workflow's OIDC token for
      a short-lived API key for that user, so no long-lived key is stored.
   4. If nuget.org refuses the first push of the new `Slackblocks` package ID
      through trusted publishing, bootstrap it the way npm needed: create an API
      key scoped to push new packages matching `Slackblocks`, store it as the
      `nuget` environment secret `NUGET_API_KEY`, and run the release. The
      publisher uses the key while the secret exists and trusted publishing
      otherwise, so **delete `NUGET_API_KEY`** once the package exists.

   The C# publisher runs the full test suite, packs with package validation, and
   pushes the package and its symbols with `--skip-duplicate`. .NET CI's
   **NuGet package** job packs and pushes to a local feed on every relevant pull
   request, so packaging problems surface before a release.

7. **RubyGems trusted publishing** — the first gem was published in 2.5.0.
   Keep the trusted publisher for gem `slackblocks`, repository
   `nicklambourne/slackblocks`, workflow `publish-rubygems.yml`, and environment
   `rubygems`. Configure a required reviewer for the GitHub environment if
   release approval is desired. The publisher exchanges GitHub OIDC for a
   short-lived credential; it needs no RubyGems API key.

## Java publication recovery

Maven 3.10 and Central publishing plugin 0.11 produce a bundle containing
`maven-metadata-local.xml` outside the version directory. Central rejects it.
Normal builds and tests use Maven 3.10. The publisher and signed-bundle CI job
use the separate, checksum-pinned
`java/.mvn/wrapper/release-maven-wrapper.properties` launcher on Maven 3.9.16
until a compatible publisher is available. Java language support remains 17+.
The signed-bundle CI job runs the full Maven
deploy lifecycle against a local mock Central endpoint and checks archive layout,
signatures and checksums without uploading to a registry.

If a tagged Java publication fails because of publishing tooling, fix and test
the workflow on `master`, then dispatch it with the existing tag:

```sh
gh workflow run publish-java.yml --ref master -f release_tag=java/v2.6.0
```

Recovery uses the workflow's tested Maven launcher while checking out and building
the original tag's sources and POM. The shared guard still requires the complete
ten-tag set, a clean checkout and master ancestry. Never move the release tag.
Confirm the version is absent from Maven Central before retrying, and verify its
availability afterwards; a validated deployment may still be propagating.

## Rust activation and first publication

The initial 2.6.0 bootstrap below is historical. Rust is already published;
ongoing releases use the ten-language coordinator and the current version.

The implementation train kept publication disabled until this release-readiness
change. Preparing or merging release files does not create tags or publish packages.

1. Recheck availability of `slackblocks` on crates.io immediately before the first
   publication. The crate was absent on 9 October 2026; that does not reserve the
   name. The publishing account must have a verified email. For subsequent
   releases, confirm the intended account still owns the crate.
2. Keep the GitHub environment **`crates-io`** restricted to deployment tags
   **`rust/v*`**, with the intended reviewer policy. The workflow identity is
   repository **`nicklambourne/slackblocks`**, file **`publish-crates.yml`**,
   environment **`crates-io`**. PR jobs receive neither registry secrets nor
   `id-token: write`.
3. The selected authentication mode uses the environment secret **`CRATES_IO_TOKEN`**
   for the first publication and later releases. Its scopes must allow creating
   the `slackblocks` crate and publishing new versions of that crate. Track its
   expiry and rotate it in the environment when needed. Never put the token in
   source, command arguments or release notes. See the official
   [token guidance](https://blog.rust-lang.org/2023/06/23/improved-api-tokens-for-crates-io/).
   The library's explicit release configuration is:

   ```toml
   [package]
   publish = ["crates-io"]

   [package.metadata.slackblocks-release]
   authentication = "token"
   ```

   The conformance and transport integration packages stay unpublished. There is
   no automatic token fallback if trusted publishing is selected. Both modes
   reject an existing target version, including a yanked version.
4. Keep all stored versions and lockfiles aligned at 2.6.0, date all seven
   changelogs consistently and match Java's reproducible timestamp to that date.
   The outgoing six-language 2.5.0 documentation is already frozen; **do not
   create it again**. The release-readiness change updates current installation
   examples, release labels, crates.io badges and docs.rs links for 2.6.0.
5. Run the Rust matrix and **Rust quality and package** checks, extracted guide
   snippets, generated API checks and the full documentation build. PR validation
   exercises Cargo's native publish dry run and independently reproduces the
   archive without credentials. Actual publication repeats the build, package and
   consumer checks before authentication. Register the Rust matrix/quality and
   release-build checks in branch protection once their workflows exist on master;
   preserve the existing required docs and other-language checks. The release
   workflow reports skipped checks on unrelated PRs so required check names do
   not leave those PRs waiting indefinitely. Verify actual test steps and GitHub
   runner metadata.
6. Once the release is authorized, dispatch **Coordinated Release** from
   `master` with version `2.6.0`. It creates all seven annotated tags atomically and
   monitors all seven publishers. Approve `crates-io` if its reviewer policy
   requires approval. The Rust publisher uses the token only after release guards
   and artifact comparisons pass.
7. Verify the exact version on crates.io and its rustdoc build on docs.rs. Compile
   and execute a fresh consumer with `slackblocks = "=2.6.0"` on MSRV and stable,
   without a path or patch override. Confirm package contents and a representative
   serialized payload. Record the run URL, registry version, checksum and docs.rs
   result. A dry run cannot substitute for this installed-registry check.
8. Trusted publishing is an optional later migration. It currently requires an
   existing published crate; see the [official documentation](https://crates.io/docs/trusted-publishing).
   Configure the crate's trusted publisher with the exact repository, workflow
   and environment from step 2, then change `authentication = "trusted"` in a
   reviewed PR. Verify the credential exchange in the authorized release workflow
   before revoking the API token and deleting `CRATES_IO_TOKEN`. Until that
   migration, subsequent releases continue using the explicit token mode.

### Rust artifact identity and recovery

The build job uses Cargo **1.85.0** to prepare the distributable and uploads the
`.crate` plus `release.json` containing its commit, version, toolchain, auth mode
and SHA-256. A second job downloads and reproduces it on a fresh runner on every
PR, without registry credentials. The protected publish job downloads that same run’s artifact,
checks all metadata and the checksum, then reproduces the archive with the exact
packaging toolchain. A byte mismatch stops publication before authentication.
Cargo's final publish uses the same clean checkout, lockfile and toolchain;
`--no-verify` avoids repeating compilation after the archive and consumers have
already passed verification. It does not bypass the release/artifact guards.

Registry errors fail closed. An existing target version is never uploaded again,
even if yanked. If crates.io already has the version, verify its checksum against
the recorded artifact, complete the installed-consumer/docs.rs checks, and create
a missing GitHub Release from the existing tag separately. If only GitHub Release
creation failed, re-run that failed job, rather than the successful publishing job.
Never move the tags.

Useful read-only/local checks (Python 3.11+, plus the documented Rust toolchains):

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py' -v
GITHUB_EVENT_NAME=pull_request python3 .github/scripts/verify-release.py coordinator
python3 rust/bin/check-publish-dry-run.py
```

These commands neither activate publishing nor create tags. The Cargo dry run
requires a clean committed checkout; use the PR workflow for the exact proposed
commit. Run the guard's dispatch/publisher modes only when testing a concrete
release ref; those modes are also read-only and enforce master ancestry, release
metadata and the complete tag set.

## PHP activation and first publication

The library is prepared for **PHP 8.2+ on 64-bit systems** and package
`nicklambourne/slackblocks`. Packagist indexes the existing
[`nicklambourne/slackblocks` monorepo](https://github.com/nicklambourne/slackblocks).
Its root `composer.json` maps `Slackblocks\` to `php/src/` and points stable
versions at a small PHP-only GitHub release ZIP. Native source installs retain
the full monorepo and use the same autoload mapping. Development remains in
`php/`; regenerate the public descriptor with
`python3 php/bin/package_manifest.py` when changing `php/composer.json`.
The [Packagist package documentation](https://packagist.org/about) explains
registration, tag-derived versions and GitHub update hooks.

### One-time maintainer setup

1. Merge the reviewed implementation with publication still disabled. The root
   `composer.json` must exist on the default branch before registration; it has
   no `version` key. Do not create a stable Composer tag manually.
2. Register **`https://github.com/nicklambourne/slackblocks`** on Packagist as
   `nicklambourne/slackblocks`. Verify the intended account owns the package and
   the returned repository URL matches. A dev-only listing is sufficient for
   readiness; the first stable version comes from the publisher's `vX.Y.Z` tag.
   Missing registration or an unrelated package with the same name must fail.
3. Configure Packagist's GitHub auto-update integration for this repository.
   Verify its hook delivers successfully and that an update refreshes the dev
   branch's commit. The release workflow uses this integration for indexing;
   it does not store a Packagist write token.
4. Create the GitHub environment **`packagist`** in this repository. Permit
   `master` for coordinator readiness and `php/v*` for publication, with the
   desired reviewer policy. Both jobs use the built-in **`GITHUB_TOKEN`** with
   `contents: write`. No second repository or deploy key is required. Ensure
   repository tag rules permit the workflow to create `v*` tags. A Git push dry
   run checks connectivity and tag conflicts, but cannot prove server-side tag
   rules will permit the eventual write.
5. Once registration, update delivery and environment permissions are verified,
   change `php/release.json` to `"enabled": true` in a reviewed activation
   change. Before creating any of the eight language tags, the coordinator runs
   strict release checks, verifies Packagist's package/repository identity, and
   rehearses the conventional tag push. Missing setup blocks the whole release.

Registration was verified on 2026-10-11: Packagist lists `nicklambourne` as the
maintainer, points to this monorepo and indexes the current default-branch commit.
The GitHub Packagist push hook is active and its delivery was accepted. The
`packagist` environment permits `master` and `php/v*`; it needs no registry secret.

### Required PHP checks

Branch protection requires the PHP 8.2–8.5 native matrix, `PHP quality and
package`, all four locked/lowest/latest sending checks, and `PHP release checks`.
The last check requires both artifact consumers for relevant changes and reports
success for explicitly unrelated changes. Keep these checks available on every PR.

### Artifacts, publication and retry

`php/bin/release.py prepare` exports committed, allowlisted files into
`php/dist/slackblocks-php.zip`, with fixed file order, permissions and timestamps.
It contains the root descriptor and PHP runtime, licenses, documentation and
consumer example under `php/`. Tests, dependencies and other languages are
excluded. The accompanying `release.json` records the monorepo commit,
timestamp, version, package, repository, archive SHA-256 and every file hash.
`verify` reproduces those bytes from the same commit. `consumer` installs the
unchanged ZIP through Composer in a fresh application; `consumer --source`
verifies a real Git source install of that commit. CI runs both on PHP 8.2 and
8.5 before publication.

The protected publisher follows this order:

1. Reverify the tested artifact, Packagist registration and existing tag identity.
2. Create or resume a **draft** GitHub release for `php/vX.Y.Z`. Upload the ZIP
   and provenance without overwriting existing assets, download them and compare
   their exact bytes. Publish the draft only after both assets are verified.
3. Create the deterministic annotated **`vX.Y.Z`** tag in this same repository,
   pointing at the original monorepo commit. This makes the version visible to
   Packagist only after its archive exists. The `php/vX.Y.Z` workflow tag remains
   part of the coordinator's eight-tag atomic push; `vX.Y.Z` is created later.
4. Install the exact indexed version through Packagist using both archive and
   source modes. Check the transport, repository, source/dist commit references,
   expected archive URL and all packaged file hashes, then run the installed
   native consumer. Archive installs must contain exactly the allowed files.

GitHub's release listing can briefly lag successful creation or publication.
The publisher waits up to 55 seconds for the updated state; a timeout fails
visibly and can be retried from the same tagged workflow.

An interrupted draft upload can resume. An existing public release must already
contain both identical assets; the publisher never edits it. Tag retries accept
only the identical annotated tag object and never move refs or rewrite the
default branch. Conflicting assets or tags stop publication. If the archive is
public but creating the Composer tag fails, repair the permission/tag-rule issue
and rerun the same tagged workflow.

Indexing retries are bounded to twelve archive-install attempts, with 15-second
waits; content mismatches fail immediately. A timeout fails visibly. Repair
Packagist's update integration and rerun the same workflow; verify both installed
forms before declaring success. Stable installs default to the small release
ZIP. Unreleased branches have no such archive and require `--prefer-source`.

Before the first release, date all eight changelogs, align Java's output timestamp,
replace the neutral PHP preparation badge with the Packagist version badge,
and update checkout-only PHP installation wording. After publication, enable
Packagist collection in the Noodle dashboard companion, verify the eighth version
and sixth download source, and update the README aggregate description. The
public badge still exposes only the aggregate. Do not activate the collector
before an indexed stable release; unpublished PHP is not a measured zero.

The first PHP release is part of the authorized 2.7.0 coordinated release.
Keep the audit and comprehensive implementation plan in scratch.

## Elixir activation and first publication

The first Elixir release is **2.8.0**. The implementation train kept
`elixir/release.json` disabled; the maintainer approved merge and publication on
18 October 2026. The activation change enables the API-key publisher. The
checklist below records the required setup and gates for the first publication.

1. Finish review of all six PRs and the disabled monitoring companion. Verify
   the complete native/contract/API, quality, HTTP, artifact, Erlang release and
   documentation gates, preserving all existing language support floors.
2. Create a personal Hex account. GitHub signup automatically confirms the
   imported email; no separate Hex verification email is required. For password
   signup, follow the verification link Hex emails you. Confirm that the public
   `slackblocks` name is available, or belongs to that account. Set the confirmed
   Hex username in `elixir/release.json`'s `owner` field; do not guess it from GitHub.
3. Create the protected GitHub environment **hex**, permitting the coordinated
   master readiness job and `elixir/v*` publisher tags. Store **HEX_API_KEY** there.
   The first release needs `api:write`. Later key-based releases can use package
   permission for `hexpm/slackblocks` plus `api:read` for Hex 2.5.1 account discovery.
   Keep `auth_mode: api-key` explicit; missing credentials do not trigger another
   authentication mode. No PR job receives this secret.
4. [Hex now documents workload identities](https://hex.pm/docs/trusted-publishers)
   for existing packages. They cannot bootstrap a new package. A later reviewed
   change may implement/test OIDC and revoke the bootstrap key; the present
   workflow deliberately implements only the tested API-key path.
5. Keep **Elixir native checks**, **Elixir quality and package**, **Elixir Erlang
   compatibility**, **Elixir sending** and **Elixir release checks** required in
   branch protection/rulesets. They were added on 18 October 2026, preserving the
   existing 51 checks and strictness for a total of 56 required checks. Inspect
   real relevant/unrelated runs and actual GitHub-provided runner metadata when
   changing this configuration.
6. In a separate activation change, resolve any previous registry discrepancy,
   date all ten changelogs together, align Java's output timestamp, populate the
   verified Hex owner and set `enabled: true`. Review the complete change before
   authorizing the release. No release dates or account settings are implied by
   the implementation PRs.
7. The coordinator validates the complete train, then checks Hex account/email,
   the authenticated key’s exact publish permission and existing package ownership
   through read-only `/api/auth`, `/api/keys/{name}` and package-owner requests.
   API write keys remain valid after the first publication; package keys must name
   `hexpm/slackblocks`. No credentials or granted scopes are changed. It
   checks the proposed artifact against any existing version and runs the full
   authenticated `mix hex.publish --dry-run --yes` **before creating tags**.
   This cannot reserve the name or prove a future write will succeed; the actual
   publisher still verifies registry state and the upload result.
8. The publisher builds and reproduces the real Hex tarball with Elixir 1.16.3,
   OTP 26.2 and Hex 2.5.1 from the same immutable commit. `mix hex.publish` rebuilds
   from that source; it does not upload an arbitrary saved archive. Compare the
   registry's outer SHA-256 with the tested artifact, then verify HexDocs and
   fresh exact-version Hex consumers on minimum/current compilers.
9. Activate Hex monitoring only after a real stable version is available and
   collection succeeds. Until then it is absent from the required download sum,
   rather than represented as zero. Verify the public badge still exposes only
   the total and the project website consumes it once.

PR checks build packages and ExDoc, inspect/install the actual archive, and run
`mix hex.publish docs --dry-run` with no credentials and isolated Hex config.
They do **not** use a fake key: Hex 2.5.1's complete publisher dry run performs
account discovery. Protected readiness is the place for that check.

If package upload succeeds but docs fail, rerun the same tag to finish docs.
Registry/docs visibility waits are bounded. An uncertain upload response causes
an identity lookup, not another write. GitHub release recovery uses the exact tag,
compares existing asset checksums, and uploads only missing assets.

## Haskell activation, publication and recovery

Haskell first published in **3.1.0** on 28 October 2026. The protected
coordinator authenticated `nicklambourne` before creating tags. The publisher
verified the public source archive and native Haddock against its tested assets,
and fresh minimum/current GHC registry consumers passed. `first_publication` is
now false: subsequent releases require the existing package and maintainer
membership. The protected `hackage` environment permits master readiness and
`haskell/v*` publication using `HACKAGE_TOKEN`. Metadata presence alone does not
prove authentication; every release repeats the protected account checks.

1. Obtain a verified Hackage account and uploader membership. Confirm package-name
   availability again; after first publication, confirm the account appears in
   the package's maintainers. Set the verified username in `haskell/release.json`.
2. Create the protected GitHub environment **hackage** for repository
   `nicklambourne/slackblocks`, allowing master readiness and `haskell/v*` tags.
   Store a dedicated **HACKAGE_TOKEN** created in Hackage account management.
   The documented API token is account-wide; do not describe it as package-scoped
   or OIDC. Limit the account's package memberships and revoke/rotate the token
   when no longer needed. No supported trusted-publishing flow is assumed.
3. Require the Haskell native, quality, HTTP, dependency and package jobs, including
   **Build and verify Hackage release**, before activation. Review actual runner
   executions on minimum/current compilers; never replace existing required jobs.
4. After owner approval, date all ten changelogs, set Java's output timestamp,
   review `first_publication: true`, then set `enabled: true`. First-publication
   mode permits an absent package only for an authenticated uploader. Existing
   packages always require explicit maintainer membership. Set it false after
   the first successful release. The shared guard blocks every publisher while
   disabled; the coordinator checks account identity and permissions before tags.
   The authenticated account-management redirect proves both the expected owner
   and an enabled account: Hackage rejects disabled accounts during token
   authentication. Its separate account-status JSON resource requires server
   administrator membership and must not be queried by an ordinary uploader.
5. PR builds use GHC 9.6.7, Cabal 3.16.1.0 and the checked-in dependency receipt.
   They test the actual sdist's five suites, generate native Hackage-mode Haddock,
   reproduce the source archive, and retain both assets plus commit/tool/lock/
   resolved-dependency/checksum metadata. The native matrix separately exercises
   extracted archives and fresh API/HTTP consumers. No credential is used on PRs.
6. The tag-bound publisher verifies the tested assets and reproduced source before
   using a token. Cabal receives it in a temporary mode-0600 `hackage-token` config,
   never in command arguments. Only missing source/docs are uploaded, with explicit
   `--publish`; the package bytes and documentation member contents must then match.
   A source metadata revision must also match the tested Cabal descriptor. Fresh
   minimum/current registry consumers precede the exact-tag GitHub Release.
7. Activate the Hackage dashboard collector and live registry badge only after the
   public version and all-time download counter are verified. The companion enabled
   Hackage as the eighth required source after 3.1.0; it never fabricates totals.

Credential-free commands (no publication):

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py' -v
python3 haskell/bin/release.py prepare
python3 haskell/bin/release.py verify
```

If an upload fails or delivery is uncertain, stop and inspect the registry before
retrying at the **same** tag. The tool does not automatically retry writes. Matching
source is reused; missing docs can be completed. Conflicting source or documentation
fails closed, and existing GitHub assets are compared, never overwritten. Hackage
can generate docs independently; a differing existing docs archive needs maintainer
review, not automatic replacement. Do not move tags, delete published versions, or
silently revise dependency bounds to repair a bad release. Use the next coordinated
patch version for a defective artifact. Authentication/readiness checks are not
publication or live Slack acceptance evidence.

Official contracts checked: [Cabal 3.16 upload and sdist](https://cabal.readthedocs.io/en/3.16/cabal-commands.html#cabal-upload),
[Hackage API](https://hackage.haskell.org/api),
[Hackage account identity and groups](https://github.com/haskell/hackage-server/blob/master/src/Distribution/Server/Features/Users.hs),
[Hackage enabled-account authentication](https://github.com/haskell/hackage-server/blob/master/src/Distribution/Server/Framework/Auth.hs),
[documentation storage](https://github.com/haskell/hackage-server/blob/master/src/Distribution/Server/Features/Documentation.hs),
and [Cabal token configuration](https://github.com/haskell/cabal/blob/cabal-install-v3.16.1.0/cabal-install/src/Distribution/Client/Config.hs).

## Coordinated release procedure

The docs site serves the current package version live (`lastVersion:
"current"`) and lists every earlier release as a frozen snapshot in the version
dropdown. Each release therefore has to freeze the version it is moving *off*
before the new version takes over as current — otherwise that version vanishes
from the dropdown. CI enforces this: the `check:release-snapshots` guard fails
if any released `python/v*` tag other than the current package version is
missing from `docs/versions.json` (or the legacy manifest).

The outgoing eight-language 2.7.0 snapshot is already frozen for the Elixir
train from source commit `70ffab589935d98d8fe63bb532d65d3e2b5d48a1`.
Its eight API references were generated before changing versions or adding Elixir
panels. `docs/release-snapshots/2.7.0.json` records its language set and file hashes;
`check:release-snapshots` also verifies those hashes. Do not recreate it.

1. On one branch, freeze the **outgoing** docs version — the value currently in
   `python/pyproject.toml`, before you bump it — so it survives as a dropdown
   entry once the new version becomes current:

   ```sh
   pnpm --filter @slackblocks/docs generate
   pnpm --filter @slackblocks/docs exec docusaurus docs:version <outgoing>
   ```

   `generate` populates the gitignored API reference so the snapshot matches a
   real build; `docs:version` then copies `docs/docs` into
   `docs/versioned_docs/version-<outgoing>` and prepends `<outgoing>` to
   `docs/versions.json`. (The very first monorepo release is the exception: its
   outgoing `2.0.0` is a legacy version already frozen in the manifest.)
2. Bump the version in every package manifest and the Java and C# version
   constants on the same branch:
   - `python/pyproject.toml` (`project.version`), and the `slackblocks` entry in
     `python/uv.lock`
   - `typescript/package.json` (`version`)
   - `java/pom.xml` (`project.version`)
   - `java/src/main/java/io/github/nicklambourne/slackblocks/Slackblocks.java`
     (`VERSION`; Java CI verifies that it matches the POM)
   - `csharp/src/Slackblocks/Slackblocks.csproj` (`Version`)
   - `csharp/src/Slackblocks/SlackblocksInfo.cs` (`Version`; the C# tests verify
     that it matches the project)
   - `ruby/lib/slackblocks/version.rb` (`VERSION`) and the own-gem entries in `ruby/Gemfile.lock`
   - `rust/Cargo.toml` (`package.version`) and the own-crate entries in
     `rust/Cargo.lock`, `rust/integrations/Cargo.lock`, and
     `docs/examples/multiselect-compat/rust/Cargo.lock`. Refresh each Cargo
     workspace after changing the version, then run its checks with `--locked`;
     the shared preflight rejects a stale entry in any of these lockfiles.
   - `php/src/Version.php` (`PACKAGE`), `php/integrations/composer.json` (both
     the exact requirement and path repository version), and its own-package
     entry in `php/integrations/composer.lock`. Composer's library manifest must
     omit `version`; Packagist derives it from the monorepo’s conventional `vX.Y.Z` tags.
   - `elixir/mix.exs`, the exact path dependency requirement in
     `elixir/integrations/mix.exs`, and `elixir/erlang/rebar.config`. Mix path
     dependencies have no own-package lock entry; test the loaded version too.
   - `haskell/slackblocks.cabal` (`version`); the shared guard also checks the
     generated `specVersion` and empty conformance skip list.
   - the pinned versions in the installation examples of `README.md`,
     `java/README.md`, `docs/docs/quick-start.mdx`, and
     `docs/docs/usage/installation.mdx`

   For a new major release, also change the Go semantic import path in
   `go/go.mod` from `/v3` to `/vN`, update every Go import in code and docs,
   and update the shared release preflight’s module-path policy as needed. A coordinated
   4.0.0 release therefore requires a Go `/v4` module; the
   existing `/v3` path cannot publish `go/v4.0.0`.
3. Add a `## [X.Y.Z] — YYYY-MM-DD` section to `python/CHANGELOG.md`,
   `typescript/CHANGELOG.md`, `go/CHANGELOG.md`, `java/CHANGELOG.md`,
   `csharp/CHANGELOG.md`, `ruby/CHANGELOG.md`, `rust/CHANGELOG.md`, `php/CHANGELOG.md`, `elixir/CHANGELOG.md`, and `haskell/CHANGELOG.md`. The
   publish workflows extract the matching section for their GitHub Release
   notes. Pull requests may use `Unreleased` while the release is prepared, but
   replace it with the release date before dispatching: the coordinator rejects
   headings without a date, and dates that differ between changelogs.
4. Set `project.build.outputTimestamp` in `java/pom.xml` to the same date,
   such as `2026-09-20T00:00:00Z`. The value makes the Java JARs reproducible,
   and the coordinator rejects a release whose timestamp does not match the
   changelog date.
5. Merge to `master` and wait for CI to pass.
6. In GitHub Actions, open **Coordinated Release**, select **Run workflow**,
   keep the branch set to `master`, and enter `X.Y.Z`. The equivalent CLI
   command is:

   ```sh
   gh workflow run coordinated-release.yml --ref master -f version=X.Y.Z
   ```

7. The coordinator first verifies PHP registry/repository readiness inside the
   protected `packagist` environment and authenticated Hex readiness in `hex` and Hackage owner/uploader/package readiness in `hackage`, before creating any tags. It then atomically pushes `python/vX.Y.Z`, `ts/vX.Y.Z`,
   `go/vX.Y.Z`, `java/vX.Y.Z`, `csharp/vX.Y.Z`, `ruby/vX.Y.Z`, `rust/vX.Y.Z`, `php/vX.Y.Z`, `elixir/vX.Y.Z`, and `haskell/vX.Y.Z`,
   then dispatches and monitors all ten publishers.
   PHP publishes verified GitHub release assets before exposing its Composer
   version tag and checking Packagist. The other publishers create their GitHub
   Releases after their registry steps succeed.
8. **Java only:** the publisher uploads the bundle and waits for Central to
   validate it, and `autoPublish` then publishes it. Central can take around
   30 minutes to serve a newly published version. Confirm it arrives at
   `https://repo1.maven.org/maven2/io/github/nicklambourne/slackblocks/X.Y.Z/`
   with the binary, sources, and Javadoc JARs, the POM, and a `.asc` signature
   for each. A published version can never be replaced, so fix any problem by
   releasing a new patch version of every package.
9. **Ruby only:** approve the `rubygems` environment deployment if it has
   required reviewers. Confirm `https://rubygems.org/gems/slackblocks/versions/X.Y.Z`
   lists the new gem, then install that exact version in a clean location and
   render a sample payload.
10. **C# only:** approve the `nuget` environment deployment if it has required
   reviewers. NuGet indexes a new version within minutes; confirm
   `https://www.nuget.org/packages/Slackblocks/X.Y.Z` lists it. NuGet versions
   cannot be deleted or re-uploaded, only unlisted.

If the coordinator is unavailable, complete the same PHP readiness check with
an authenticated maintainer account and verified Packagist registration, plus
the authenticated Hex and Hackage readiness checks below,
then create all ten signed tags at the same commit and push them atomically.
Leave `vX.Y.Z` creation to the PHP publisher after it verifies the public assets. GitHub does not generate tag-push workflow
runs when more than three tags are pushed at once, so dispatch each publisher
explicitly at its tag after the push:

```sh
GITHUB_EVENT_NAME=workflow_dispatch GITHUB_REF=refs/heads/master REQUESTED_VERSION=X.Y.Z \
  python3 .github/scripts/verify-release.py coordinator
gh auth setup-git --hostname github.com
GITHUB_REF=refs/heads/master python3 php/bin/release.py readiness
# With the approved HEX_API_KEY supplied securely in the environment:
python3 elixir/tools/release.py readiness
python3 haskell/bin/release.py readiness
git tag -s python/vX.Y.Z -m "slackblocks X.Y.Z (Python)"
git tag -s ts/vX.Y.Z -m "@nicklambourne/slackblocks X.Y.Z (TypeScript)"
git tag -s go/vX.Y.Z -m "slackblocks X.Y.Z (Go)"
git tag -s java/vX.Y.Z -m "slackblocks X.Y.Z (Java)"
git tag -s csharp/vX.Y.Z -m "Slackblocks X.Y.Z (C#)"
git tag -s ruby/vX.Y.Z -m "slackblocks X.Y.Z (Ruby)"
git tag -s rust/vX.Y.Z -m "slackblocks X.Y.Z (Rust)"
git tag -s php/vX.Y.Z -m "slackblocks X.Y.Z (PHP)"
git tag -s elixir/vX.Y.Z -m "slackblocks X.Y.Z (Elixir)"
git tag -s haskell/vX.Y.Z -m "slackblocks X.Y.Z (Haskell)"
git push --atomic origin python/vX.Y.Z ts/vX.Y.Z go/vX.Y.Z java/vX.Y.Z csharp/vX.Y.Z ruby/vX.Y.Z rust/vX.Y.Z php/vX.Y.Z elixir/vX.Y.Z haskell/vX.Y.Z
gh workflow run publish.yml --ref python/vX.Y.Z
gh workflow run publish-npm.yml --ref ts/vX.Y.Z
gh workflow run publish-go.yml --ref go/vX.Y.Z
gh workflow run publish-java.yml --ref java/vX.Y.Z
gh workflow run publish-nuget.yml --ref csharp/vX.Y.Z
gh workflow run publish-rubygems.yml --ref ruby/vX.Y.Z
gh workflow run publish-crates.yml --ref rust/vX.Y.Z
gh workflow run publish-packagist.yml --ref php/vX.Y.Z
gh workflow run publish-hex.yml --ref elixir/vX.Y.Z
gh workflow run publish-hackage.yml --ref haskell/vX.Y.Z
```

Tags created by the coordinator are annotated as `github-actions[bot]` but
are not signed with a maintainer's personal key; CI deliberately does not
store that private key.

## Hex archive reproduction and recovery

Hex 2.5.1 traverses directories in filesystem order. The release packager sorts
new archive inventories and reproduces older tested inventories in their recorded
order, while still requiring identical full archive bytes and source metadata.
Publication uploads that exact tested archive; it does not run an implicit rebuild.

If an immutable tagged publisher failed before uploading because its fresh runner
produced a different file order, keep its successful build artifact and all tags.
After the corrected tooling passes CI on master, run **Recover Tested Hex Release**
with the existing `elixir/vX.Y.Z` tag and original publisher run ID. It verifies the
original hosted build, artifact provenance, source commit, complete coordinated
tag set, metadata and full checksum before entering the existing publication path.
It uploads only missing content, verifies minimum/current registry consumers and
completes the original GitHub assets without overwriting them. Original failures
remain part of the release evidence. Never rerun an uncertain upload blindly.

## Exact NuGet consumer verification

A successful pack or local-feed install does not establish public availability.
The NuGet publisher now restores the exact tagged version from nuget.org into a
fresh external consumer before creating its GitHub Release. It uses an exact
`[X.Y.Z]` PackageReference, clears inherited sources/fallback feeds, isolates
package and HTTP caches, checks the resolved version/source, and executes native
construction, serialization and validation. The package SHA-256, attempt count
and restore/build logs are retained as `nuget-public-consumer`.

To verify without publishing, choose a new disposable directory outside your checkout:

```bash
python3 .github/scripts/verify-nuget-consumer.py --version X.Y.Z --workdir "$RELEASE_SCRATCH/nuget-check"
```

`--attempts 6` permits at most six clean restores, waiting ten seconds only after
`NU1102` (version not found), with no other restore errors. Other restore/build
errors fail immediately. Preserve
the receipt and failure logs; do not substitute an older version or a local feed.
Registry indexing can take longer than this bound: investigate and rerun the
verification, rather than repeatedly publishing or changing tags.

On 13 October 2026, the public flat-container index still listed 2.6.0 as its
newest version while candidate metadata was 2.7.0. This records an availability
gap, not evidence that a publish was attempted or permission to publish. Check
the existing tag, publisher run, protected-environment approval and registry
state first. Recovery uses the existing tagged publisher and its environment
approval; do not move the tag, bump a version merely to bypass the check, or
regard a locally built 2.7.0 package as a registry receipt.

## Partial-failure recovery

The ten tags are created atomically, but ten publishing targets cannot be
updated as one transaction. If one publisher fails after another succeeds,
re-run the failed publisher from its existing workflow run; never move the
tags or republish an already released version.

Inspect the registry state before re-running a failed publisher:

- **PyPI** — `uv publish` runs with
  `--check-url https://pypi.org/simple/slackblocks/`, so files already
  uploaded by a partially failed run are skipped instead of erroring.
- **npm** — the publish is a single atomic upload; if it failed, re-running
  simply retries it. If it already succeeded, npm rejects the duplicate
  version, which tells you the registry side is done.
- **Go** — the tag is the published module version. Re-run the workflow if only
  verification or GitHub Release creation failed; do not move or replace a
  public module tag.
- **Maven Central** — published versions are immutable. If the Central
  Portal shows the deployment as **validated** but not published, publish or
  drop it in the portal rather than re-running the workflow: a second upload of
  the same version is rejected. Re-run the workflow only if no deployment for
  the version exists, or after dropping a failed one. If Central already lists
  the version, treat the registry step as complete.
- **NuGet** — the push uses `--skip-duplicate`, so a version NuGet already holds
  is skipped rather than failing, and re-running completes whatever is missing,
  such as the symbols package or the GitHub Release.
- **RubyGems** — a gem version cannot be pushed twice. If RubyGems already
  lists the version, treat publication as complete and create a missing GitHub
  Release separately. Re-run the publisher only if the gem is absent.
- **crates.io** — use the Rust artifact/recovery checks above. Re-run only while
  the target version is absent; complete a missing GitHub Release separately.
- **Packagist** — rerun the PHP publisher at the existing `php/vX.Y.Z` tag. It
  reproduces and verifies the release assets, completes any partial draft, and
  creates or verifies the identical annotated `vX.Y.Z` tag at the monorepo
  commit. Existing public assets and tags are immutable. If indexing failed,
  repair the Packagist update integration before retrying. Success requires
  both archive and source consumers to match the recorded commit and files.
- **Hex** — rerun at the same `elixir/vX.Y.Z` tag. The publisher reproduces the
  source archive with pinned tools and compares the public outer checksum. It
  skips an identical existing package, publishes missing docs separately, and
  verifies fresh registry consumers. A checksum mismatch or retired version
  fails; never use `--replace`, revert a shipped version or move its tag.
- **GitHub Releases** — other publishers skip their release step if a release
  for the tag already exists. PHP verifies existing assets as described above.

After a failure, check:

- PyPI: https://pypi.org/project/slackblocks/ lists the new version with both
  the sdist and the wheel.
- npm: https://www.npmjs.com/package/@nicklambourne/slackblocks shows the new
  version (with provenance).
- Go: https://pkg.go.dev/github.com/nicklambourne/slackblocks/go/v4 lists the
  new module version.
- Maven Central: https://central.sonatype.com/artifact/io.github.nicklambourne/slackblocks
  lists the new artifact version with binary, source, and Javadoc JARs.
- NuGet: https://www.nuget.org/packages/Slackblocks lists the new version.
- RubyGems: https://rubygems.org/gems/slackblocks lists the new version.
- crates.io: https://crates.io/crates/slackblocks lists the exact version and
  https://docs.rs/slackblocks has a successful rustdoc build.
- Packagist: `composer require nicklambourne/slackblocks:X.Y.Z` installs the exact
  tested archive; `--prefer-source` installs the same monorepo commit. The PHP
  publisher checks both forms, their source/dist references, all packaged file
  hashes and a native consumer before declaring success.
- Hex: the exact version/checksum, runtime and dependencies are visible at
  `https://hex.pm/packages/slackblocks`; versioned HexDocs and minimum/current
  production consumers succeed. The Elixir GitHub assets match the tested archive.
- Hackage: the source tarball SHA-256 and original Cabal descriptor match the
  tested assets, native Haddock content matches, and minimum/current GHC consumers
  resolve `slackblocks` from the public repository rather than a local archive.
- GitHub: a Release exists for each of the ten tags with the changelog notes.

If a bad artifact was published, do not delete and re-upload: registries
reject reused file names and versions. Yank, deprecate, or unlist the broken
version and release a new coordinated patch version of **all ten** packages.

## Registry availability and verification retries

A registry accepting an upload does not prove that a normal package-manager
client can install the version. NuGet and PHP run public installation checks in
separate, credential-free jobs after publication. Hackage refreshes its secure
consumer index until the exact version is listed. Verification waits are bounded
at fifteen minutes; only explicitly classified missing-version or temporary
registry responses are retryable. Authentication, checksum, source, dependency
and native execution failures remain fatal.

Availability receipts distinguish `awaiting_availability`, `available`, `verified`
and `failed`. Only `verified` with `passed: true` establishes a working consumer.
A wait that expires exits with status 75 and preserves a pending receipt; it does
not make the publisher or coordinated release successful. Resume the failed
verification job after the registry catches up, preserving successful upload
jobs, immutable tags and existing artifacts. Never retry an uncertain upload
without first reconciling the public package identity. PHP checks the ordinary
Composer p2 feed and uses isolated Composer metadata for both archive and source
installs; a Packagist page or a warmed local cache is insufficient evidence.

## Resuming a coordinated release

Dispatch **Coordinated Release** from master with the same version and `resume`
selected. The current tooling checks out the immutable Python release tag,
verifies all ten annotated tags and source ancestry, and observes the existing
publisher runs. Successful publishers are reused; active publishers keep their
run IDs. Each matrix job preserves `publisher-record-<language>-<attempt>` with
source/tooling SHAs, run/attempt IDs, official jobs, actual hosted runners and
artifact IDs/digests. Keep these records with the release evidence.

Only failed NuGet, Composer or Hackage consumer jobs with explicit pending
availability receipts may rerun automatically, once per coordinator attempt.
Successful upload jobs are not repeated. Missing runs after a prior dispatch,
unknown upload outcomes, authentication errors, changed source identities and
consumer failures stop for investigation. A pending or blocked record never
means the coordinated release is complete. A new initial dispatch for the same
source is allowed only after proving every previous attempt stopped before tag
creation, no release tags exist and no publisher was dispatched. This permits
retrying repaired readiness checks without a dummy source change. Any uncertain
tag creation or publication still requires reconciliation or resume.

Resume uses current reviewed tooling while retaining the tagged release source.
It does not recreate tags, change package bytes, repeat credential readiness
writes, or repair a failed upload automatically. Resolve a genuinely failed
publisher with its existing immutable-artifact recovery process before resuming.

After merge, **Follow Up Pending Release** checks hourly for recorded availability
waits. It may dispatch resume for an existing release only when all ten publisher
identities agree, no coordinator is active, and the original publication started
less than 24 hours ago. It also recognizes pending public-consumer or documentation
receipts. Successful, blocked, incomplete, expired and mismatched evidence does
not trigger retries. After the 24-hour window, investigate the retained failure
and resume manually. This follow-up has no publication credentials and never
starts a new version; the coordinator's upload and source guards still apply.

Publisher success also requires every job and critical step listed in
`.github/release-publishers.json` to execute successfully. Conditional token/OIDC
upload steps must have exactly one successful path. Only explicitly listed
nonessential jobs may be skipped; keep this contract aligned with publisher
workflow and matrix changes.

## Public verification and the completion record

`Verify Public Release` is read-only and runs after all publishers succeed. It can
also be dispatched independently with an exact version and immutable source SHA;
this repeats verification only. Pull requests that change release tooling exercise
the same workflow against the known published version in
`.github/release-verification.json`. Update that baseline only after a newer
coordinated release has been verified complete.

The workflow checks all ten annotated release tags, public GitHub release assets
and the plain Composer tag. It checks versioned Rust, Hex and Hackage API docs,
then installs exact packages from the public registries in isolated consumer
projects. Native layout recipes come from the immutable source. Consumers run on
Python 3.10, Node 20.19.0, Go 1.22.0, Java 17, .NET 8, Ruby 3.3, Rust 1.85.0,
PHP 8.2, Elixir 1.16.3/OTP 26.2 and GHC 9.6.7. PHP verifies both installation
transports; TypeScript checks ESM execution and CommonJS exports. Existing
publisher artifact, profile, current-runtime and documentation-snapshot gates
remain required.

`Require all ten public consumers` rejects missing, duplicate, pending, stale or
mismatched receipts and requires identical native JSON output. The coordinator
then combines those receipts with this run's successful publisher records and
public identity evidence. Only that final job writes `release-completion.json`
with `complete: true`. A green upload job or a public registry page is insufficient.
Keep the completion artifact together with the per-language install logs and
publisher records. If registry propagation outlasts a bounded wait, resume the
same coordinated version later; the original publisher run is retained and the
public verifier runs again without publication credentials.

Public identity checks require the exact asset inventory for PHP, Hex and Hackage.
Their `release.json` version/source and archive checksums must match; package
source bytes are compared with a clean checkout of the immutable release commit,
including Hex lock and Hackage dependency inputs. Implementations that do not
publish GitHub assets retain an explicitly empty inventory.

`Release Recovery Tests` exercises the real coordinator guards through a simulated
GitHub transport: failed readiness, a proven safe restart, a pending NuGet
consumer and a later resume through the completion gate. It asserts that each
upload happens once and immutable tags are preserved. The hosted fixture uses
the production dependency/condition graph (checked for drift), deliberately skips
readiness on resume, and then invokes the real read-only public consumer workflow
against the published baseline. It has no publication credentials or write
permissions and produces a recovery-test artifact, not a release completion claim.
