# GitHub write access boundary

The connected GitHub app in ChatGPT can read permitted repository content for code analysis/search, but cannot push code, updates, or pull requests. This is a product limitation, not a problem with the owner's `slumbaby` account permissions.

The new repository metadata showed the owner has admin/push rights. The ChatGPT GitHub create-file operation nevertheless returned `403 Resource not accessible by integration`. OpenAI's current GitHub connector documentation explicitly confirms that the ChatGPT GitHub app is read-only and recommends Codex for direct code generation/edit/push.

For this recovery, use the repository owner's GitHub website to upload the one bootstrap ZIP, then use a narrowly scoped GitHub Actions workflow with `contents: write` to expand and commit the source. The workflow has no Cloudflare credentials and contains no deploy command.

Official source: https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt
