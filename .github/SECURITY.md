# Security

Please report security problems privately, through **Security > Report a vulnerability** on this repository. Do not open a public issue, and do not include real API keys or private notes.

Only the latest version on `main` is maintained.

**Worth reporting:** a way for a note to leak the API key, for files outside the chosen folder to be read or sent, or for note text to go anywhere other than the OpenAI API or the provider you configured.

**Known behaviour, not a vulnerability:** note text is sent to OpenAI, and `.index/` holds a plain-text copy of it. A note can also contain text that tries to steer the model's answer, so be careful with notes you did not write.
