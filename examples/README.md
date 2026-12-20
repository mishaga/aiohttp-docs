# Examples

Run an example from the root of the repository, and open http://localhost:8080/api/docs
(`docs_settings` has another URL: http://localhost:8080/docs):

```bash
uv run -m examples.quick_start
```

| Example | What it shows |
|---|---|
| [quick_start](quick_start) | Minimal app, summary, tags, docstring as a description |
| [api_info](api_info) | Contacts, licence, terms of service, servers with variables, tags, external documentation |
| [request_body](request_body) | JSON body: constraints, defaults, examples, validation errors |
| [responses](responses) | Responses with and without a model or a description, non-standard status codes |
| [reusable_components](reusable_components) | Responses, request bodies, parameters, headers and examples used by several endpoints |
| [links](links) | How to use a response of one operation in a request to another one |
| [callbacks_and_webhooks](callbacks_and_webhooks) | Requests which the server sends to its clients, and their security |
| [path_and_query_parameters](path_and_query_parameters) | Aliases, defaults, enums, examples, deprecated and hidden parameters |
| [headers_and_cookies](headers_and_cookies) | Header and cookie parameters |
| [class_based_views](class_based_views) | Methods of `web.View` |
| [typed_view](typed_view) | `TypedView`: methods take and return Pydantic models, and are documented by annotations |
| [dependency_injection](dependency_injection) | `InjectableTypedView`: `TypedView` with dependencies from [aiohttp-di](https://pypi.org/project/aiohttp-di/) |
| [controllers](controllers) | Bound methods as handlers |
| [http_methods](http_methods) | `QUERY`, custom methods, all methods at once (`*`) |
| [deprecated_endpoints](deprecated_endpoints) | `deprecated=True`, `@warnings.deprecated`, deprecated fields |
| [nested_models](nested_models) | Nested, recursive and root models, enums |
| [generic_models](generic_models) | `Page[User]` and `Page[Book]` |
| [discriminated_unions](discriminated_unions) | Schema depends on the value of a field |
| [input_and_output_schemas](input_and_output_schemas) | Computed fields and serialization aliases: `Model-Input` and `Model-Output` |
| [security_schemes](security_schemes) | Basic, Bearer, API keys, mutual TLS, OpenID Connect |
| [endpoint_security](endpoint_security) | Global security, public endpoints, any or all schemes, optional authorization |
| [oauth2](oauth2) | All OAuth2 flows, scopes of individual endpoints |
| [subapps](subapps) | Common documentation and separate documentation of a subapp |
| [docs_settings](docs_settings) | Custom URLs, layout, switching the documentation off in production |
| [comprehensive](comprehensive) | Everything at once |
