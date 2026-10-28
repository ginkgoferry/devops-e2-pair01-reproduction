# Context-driven candidate delivery

These files are engineering candidate drafts derived from the recorded context-driven prompt.
They are not model responses. The desktop model client could not accept a new message and no
model API or local model was configured, so the files must not be reported as independently
generated model candidates.

The drafts preserve the actual iter-01 `FROM` line, project copy instructions, `WORKDIR`,
`RUN make`, and `CMD ["./hello"]`. They differ only in the explicit Debian build dependency
installation command so that the build and functional verification path remains testable.
