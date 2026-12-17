/**
 * semantic-release configuration (backend-cloud, Mini Project 4).
 *
 *   fix: ...   -> patch release (1.0.0 -> 1.0.1)
 *   feat: ...  -> minor release (1.0.0 -> 1.1.0)
 *   feat!: ... or a "BREAKING CHANGE:" footer -> major release (1.0.0 -> 2.0.0)
 *   chore: / docs: / ci: / style: / test: -> no release
 */
module.exports = {
  branches: ["main"],
  plugins: [
    // 1) Read the commit messages and decide the next version.
    ["@semantic-release/commit-analyzer", { preset: "conventionalcommits" }],
    // 2) Write the release notes from the same commits.
    ["@semantic-release/release-notes-generator", { preset: "conventionalcommits" }],
    // 3) Add the release notes to CHANGELOG.md.
    ["@semantic-release/changelog", { changelogFile: "CHANGELOG.md", changelogTitle: "# Changelog" }],
    // 4) Write the new version into the VERSION file (read by the app and by the CD workflow).
    ["@semantic-release/exec", { prepareCmd: "echo ${nextRelease.version} > VERSION" }],
    // 5) Commit CHANGELOG.md and VERSION back to main ([skip ci] prevents an endless loop).
    [
      "@semantic-release/git",
      {
        assets: ["CHANGELOG.md", "VERSION"],
        message: "chore(release): ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}",
      },
    ],
    // 6) Create the GitHub release and the tag, e.g. v1.0.0.
    "@semantic-release/github",
  ],
};
