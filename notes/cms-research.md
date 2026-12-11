# CMS research: content, roles, publishing

Scope: how WordPress, Drupal, and static-site generators (Hugo, Jekyll, Eleventy) model content, users/roles, and publishing. Researched 2026-12-11 from official documentation only (URLs in Sources). Where a page could not be read, or does not say something, the file says so rather than filling the gap.

## 1. Glossary

| Term | Plain definition | WordPress | Drupal | Static-site generators |
|---|---|---|---|---|
| Content type | A named kind of content with its own fields and rules. | Built-in `post` and `page`; developers register custom post types alongside them ([1]). | A content type is configured with fields and defaults such as "Published" and "Promoted" ([3]). | No database schema. Hugo gives a page a default type from its top-level section, overridable with the `type` front matter field ([13]). Jekyll collections must be declared in `_config.yml`, and their documents are not output unless `output: true` ([14]). Eleventy groups content by front matter tags into collections ([10]). |
| Post vs page | Post: dated, chronological content. Page: timeless content outside the blog sequence. | Posts appear in reverse chronological order; pages "live outside of the normal blog chronology" and can be nested in parent/child hierarchies ([6]). | Not a core distinction; "Content types" cover both ([3]). | Not a built-in distinction. Jekyll posts are a built-in collection ([14]); Hugo sections and page hierarchy ([13]). |
| Slug | The URL-safe name for one item. | REST API: "An alphanumeric identifier for the post unique to its type" ([7]). Edited in the Permalink field of the page sidebar ([6]). | A URL alias gives content "a more understandable name" than its system path such as `node/7` ([4]). | Hugo: `slug` front matter overrides the last URL segment ([2]). Jekyll: no `slug` field described; URL set by `permalink` ([15]). Eleventy: none documented in the page read. |
| Permalink | The permanent public URL of an item. | "The URL to each post should be permanent and never change" ([5]). Structures such as post name or custom patterns ([5]). | Path plus alias; a path is "the unique, last part of the URL for a specific function or piece of content" ([4]). | Hugo: `url` overrides the whole path, `slug` the last segment, and permalink patterns are set in config ([2]). Jekyll: `permalink` front matter ([15]). Eleventy: `permalink` controls the output file location; `index.*` writes `/`, other files write `name/index.html` ([11]). |
| Draft / published (status) | Whether an item is visible to the public. | Post status: `publish`, `draft`, `pending`, `private`, `future`, `trash` ([8]). Draft is "viewable by anyone with proper user role" ([8]). | "Published" checkbox controls public visibility ([17]). With Content Moderation, the workflow state determines publication; "The latest version of the content page is a draft and is not publicly viewable" ([18]). | Hugo: `draft: true` is not built unless `hugo --buildDrafts` ([2][12]). Jekyll: `_drafts` folder, built only with `--drafts` ([15]); `published: false` hides a post ([16]). Eleventy: draft handling not verified (see Section 5 note). |
| Revision | A saved snapshot of an item's earlier state. | Stored as child rows in the posts table with type `revision`; `WP_POST_REVISIONS` controls how many are kept; default keeps all ([9]). Autosaves: one per user ([9]). | Latest vs default revision; the default revision is what non-editors see while newer versions are reviewed ([18]). | Not documented in the pages read. Version history, if any, lives outside the generator (e.g., in the source control of the source files). |
| Role | A named set of permissions given to a user. | Default roles: Super Admin, Administrator, Editor ("can publish and manage posts including the posts of other users"), Author ("publish and manage their own posts"), Contributor ("cannot publish them"), Subscriber ([7]). Upon install an Administrator account is created ([7]). | Roles group permissions; "permissions are grouped into roles" ([19]). Built-in anonymous and authenticated roles; an Administrator role may exist depending on install profile ([19]). | Hugo, Jekyll, and Eleventy pages read do not define users or roles. |
| Capability / permission | A single, named right checked before an action. | Capabilities such as `edit_posts`, `publish_posts`, `delete_others_posts`, which roles bundle ([7][8]). REST API: the current user "must have the appropriate capability" ([20]). | "A user must be granted a permission in order to do the corresponding action on the site" ([19]). Permissions are set per role on the Edit role page ([21]). | None documented in the pages read. |
| Taxonomy | A way of grouping content. | "A Taxonomy is a fancy word for the classification/grouping of things" ([22]). Pages "by default do not allow taxonomy (categories, tags, and any custom taxonomies)" ([6]). | Vocabularies hold terms; terms attach to content through reference fields, as free tagging or a fixed list ([23]). | Hugo: taxonomies declared in config, assigned with plural front matter arrays ([24]). Eleventy: `tags` front matter builds collections ([10]). |
| Theme / template | The presentation layer that renders content. | Template hierarchy picks a file such as `single-{post-type}-{slug}.php`, `single.php`, or `page-{slug}.php`, falling back to `index.php` ([25]). | "A theme is a collection of files that define the presentation layer"; Twig is the default template engine ([26]). | Hugo: templates selected by lookup on file names and directory structure ([27]). Jekyll: `layout` in front matter ([16]). Eleventy: `layout` key in front matter, file loaded from `_includes` ([11][28]). |
| Menu / navigation | A list of links, separate from the content it points to. | Pages "can add it to your site's navigation menu" ([6]). | "Menus are a collection of links used to navigate a website" ([29]). A link is visible only if the visitor can access the page it points to ([29]). | Hugo: menu entries in front matter (`menus: main`) or config, rendered in templates ([30]). Jekyll and Eleventy: not checked. |
| Headless CMS | A CMS that serves content over an API and does not render the public site. | The REST API exposes posts; `status` defaults to `publish` on list requests ([7]). Auth: cookie + nonce, or application passwords ([20]). | JSON:API gives "RESTful CRUD" for content entities, coupled to Drupal's access systems ([31]). | Not applicable in the sense above: the generator writes files. The content source may be files or a separate system; none of the SSG pages read describe one. |
| Static export / build | Rendering all published content to plain files ahead of time. | WordPress renders on each request from the database ([6]). It is not a static export by default. | Drupal renders dynamically from the database; static export needs an add-on, not covered by the core pages read. | `hugo build` writes to `public` and skips drafts, future-dated, and expired content by default ([12]). `jekyll build` writes `_site` and cleans it on each build ([32]). Eleventy writes to `_site` by default ([11]). |

[1] https://developer.wordpress.org/plugins/post-types/ · [2] https://gohugo.io/content-management/front-matter/ · [3] https://www.drupal.org/docs/user_guide/en/structure-content-type.html · [4] https://www.drupal.org/docs/user_guide/en/content-paths.html · [5] https://wordpress.org/documentation/article/settings-permalinks-screen/ · [6] https://wordpress.org/documentation/article/create-pages/ · [7] https://wordpress.org/documentation/article/roles-and-capabilities/ and https://developer.wordpress.org/rest-api/reference/posts/ · [8] https://wordpress.org/documentation/article/post-status/ · [9] https://wordpress.org/documentation/article/revisions/ · [10] https://www.11ty.dev/docs/collections/ · [11] https://www.11ty.dev/docs/permalinks/ · [12] https://gohugo.io/getting-started/usage/ · [13] https://gohugo.io/content-management/organization/ · [14] https://jekyllrb.com/docs/collections/ · [15] https://jekyllrb.com/docs/posts/ and https://jekyllrb.com/docs/front-matter/ · [16] https://jekyllrb.com/docs/front-matter/ · [17] https://www.drupal.org/docs/user_guide/en/structure-content-type.html · [18] https://www.drupal.org/docs/8/core/modules/content-moderation/overview · [19] https://www.drupal.org/docs/user_guide/en/user-concept.html · [20] https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/ · [21] https://www.drupal.org/docs/user_guide/en/user-permissions.html · [22] https://developer.wordpress.org/plugins/taxonomies/ · [23] https://www.drupal.org/docs/user_guide/en/structure-taxonomy.html · [24] https://gohugo.io/content-management/taxonomies/ · [25] https://developer.wordpress.org/themes/basics/template-hierarchy/ · [26] https://www.drupal.org/docs/theming-drupal · [27] https://gohugo.io/templates/ · [28] https://www.11ty.dev/docs/layouts/ · [29] https://www.drupal.org/docs/user_guide/en/menu-concept.html · [30] https://gohugo.io/content-management/menus/ · [31] https://www.drupal.org/docs/core-modules-and-themes/core-modules/jsonapi-module · [32] https://jekyllrb.com/docs/step-by-step/10-deployment/

Note on WordPress roles: the summary of roles is on the roles page [7]. The Super Admin and Administrator descriptions are there too; see that page for full capability lists.

## 2. Comparison

| Aspect | WordPress | Drupal | Static-site generators (Hugo, Jekyll, Eleventy) |
|---|---|---|---|
| Content model | Posts and pages stored in the database; custom post types registered by code ([1][6]). | Content types with fields, stored as entities; taxonomy vocabularies attach as reference fields ([3][23]). | Source files with front matter; no database. Hugo sections/types, Jekyll collections, Eleventy tags/collections ([13][14][10]). |
| Roles & permissions | Roles bundle capabilities; checked on each action; REST requires the capability ([7][20]). | Roles group permissions; permissions are set per role; anonymous and authenticated roles built in ([19][21]). | Not described in the pages read. Access control is whatever hosts the files and the admin tooling. |
| Publishing model | Dynamic: each request reads the database and renders the theme ([6]). | Dynamic: renders from the database; workflow states via Content Moderation ([18]). | Build-time: a build turns source files into HTML; drafts and future items are excluded by default in Hugo ([12]). |
| Where drafts live | In the database, as rows with `draft`/`pending` status ([8]). | In the database, as a draft revision/state ([18]). | In the source files, flagged by front matter or a folder (`_drafts`); excluded from the built output unless a flag is passed ([2][15]). |

## 3. Implications for a small static-publishing CMS

These are observations from the sources above, for a CMS with two roles (admin, editor), posts and pages with draft/published status, Markdown bodies, and a static export of published content only.

- Status filtering is the usual pattern. Hugo excludes `draft: true` content from the build unless told otherwise ([2][12]). A static export that selects only published rows and never writes drafts matches this default.
- Status is a field, not a location, in WordPress (`post_status` in one table) ([8]). In Hugo and Jekyll, draft status is set per file ([2][15][16]). The docs show both models work; the choice is about where the database or files live.
- The two-role split maps onto WordPress's Administrator and Editor only loosely. In WordPress, Editors "can publish and manage posts including the posts of other users" and Administrators have all single-site admin features ([7]). Whatever the two roles can do should be stated as an explicit list, since the docs define roles as bundles of capabilities ([7][19]).
- Permission checks happen per action. WordPress REST requires the user to "have the appropriate capability to perform the action" ([20]). Drupal states "A user must be granted a permission in order to do the corresponding action" ([19]). A state-changing route needs its own check.
- Slugs are unique per type in WordPress ([7]), and Drupal aliases map a readable name to a system path ([4]). If posts and pages share a URL namespace, uniqueness rules across types need deciding.
- Hugo's `url` front matter with a leading slash resolves against `baseURL` ([2]). Eleventy writes `name/index.html` by default ([11]). Both show that a generator decides the output path from metadata, so the exporter should own the path rule.
- Jekyll cleans `_site` on each build and removes files the build did not create unless listed in `keep_files` ([32]). An exporter that writes into `site/` should likewise clear and rebuild the directory, so stale published pages cannot survive an unpublish.
- Revisions are a real feature in the larger systems: WordPress stores each saved change as a row and keeps all by default ([9]), and Drupal distinguishes latest from default revisions ([18]). The static SSG pages read do not describe revisions. Whether this project needs them is not stated in these sources.

Unverified: the Eleventy draft-content tip page (https://www.11ty.dev/docs/tips/draft-content/) returned HTTP 404 when fetched, and the Eleventy docs index page did not describe drafts. No Eleventy draft mechanism is claimed above. The Hugo content-types page (https://gohugo.io/content-management/types/) also returned 404; Hugo type information comes from the sections page [13] instead. Several Drupal URLs redirected from www.drupal.org to new.drupal.org; the new.drupal.org copies of those pages returned 404 when fetched, so only the www.drupal.org URLs listed in Section 4 were used.

## 4. Sources

Official documentation only. Each URL was read on 2026-12-11.

WordPress
- https://developer.wordpress.org/plugins/post-types/ (custom post types; built-in `post` and `page` not described on this page)
- https://developer.wordpress.org/plugins/taxonomies/ (taxonomy definition; default categories/tags not named on this page)
- https://developer.wordpress.org/themes/basics/template-hierarchy/ (template lookup order)
- https://developer.wordpress.org/rest-api/reference/posts/ (status values; slug definition)
- https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/ (nonces, application passwords, capability check)
- https://wordpress.org/documentation/article/roles-and-capabilities/ (roles and their summaries)
- https://wordpress.org/documentation/article/post-status/ (post statuses; pending review workflow)
- https://wordpress.org/documentation/article/revisions/ (revision storage, WP_POST_REVISIONS, autosaves)
- https://wordpress.org/documentation/article/settings-permalinks-screen/ (permalink structures)
- https://wordpress.org/documentation/article/create-pages/ (posts vs pages; slug editing; dynamic rendering; taxonomy on pages)

Drupal (drupal.org user guide and docs)
- https://www.drupal.org/docs/user_guide/en/structure-content-type.html (content type fields; Published and Promoted defaults)
- https://www.drupal.org/docs/user_guide/en/content-paths.html (paths, aliases)
- https://www.drupal.org/docs/user_guide/en/user-concept.html (users, roles, permissions, anonymous/authenticated roles)
- https://www.drupal.org/docs/user_guide/en/user-permissions.html (assigning permissions to roles)
- https://www.drupal.org/docs/user_guide/en/menu-concept.html (menus and menu links)
- https://www.drupal.org/docs/user_guide/en/structure-taxonomy.html (vocabularies, terms, reference fields)
- https://www.drupal.org/docs/8/core/modules/content-moderation/overview (workflow states; latest and default revisions)
- https://www.drupal.org/docs/theming-drupal (themes; Twig)
- https://www.drupal.org/docs/core-modules-and-themes/core-modules/jsonapi-module (JSON:API)

Static-site generators
- https://gohugo.io/content-management/front-matter/ (draft, publishDate, expiryDate, slug, url)
- https://gohugo.io/content-management/urls/ (slug, url, permalinks precedence)
- https://gohugo.io/content-management/organization/ (sections; default content type; `type` override)
- https://gohugo.io/content-management/taxonomies/ (taxonomies and terms)
- https://gohugo.io/content-management/menus/ (menu entries; rendering)
- https://gohugo.io/getting-started/usage/ (hugo build; --buildDrafts, --buildFuture)
- https://gohugo.io/templates/ (template lookup overview)
- https://jekyllrb.com/docs/posts/ (_drafts folder, --drafts)
- https://jekyllrb.com/docs/front-matter/ (front matter; permalink; published: false)
- https://jekyllrb.com/docs/collections/ (collections; output)
- https://jekyllrb.com/docs/step-by-step/10-deployment/ (build output; _site cleaned)
- https://www.11ty.dev/docs/ (overview; _site default output)
- https://www.11ty.dev/docs/collections/ (tags; collections)
- https://www.11ty.dev/docs/data-frontmatter/ (front matter formats; permalink)
- https://www.11ty.dev/docs/permalinks/ (output paths)
- https://www.11ty.dev/docs/layouts/ (layout key)
