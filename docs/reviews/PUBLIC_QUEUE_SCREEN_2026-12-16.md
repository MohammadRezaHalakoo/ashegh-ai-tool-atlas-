# Public Atlas queue screen — 2026-12-16

Scope: public queues only. No installation, execution, connection, private input, catalogue mutation, editorial approval, legal clearance, security assurance or performance claim. A source existing is not approval. Do not copy this screen into Pages.

## Inputs and coverage

- A: 676 rows, `data/discovery_candidates.json` blob `ac87978e81bbe41c25e7a249727b269d8f83ab24`; used existing promotion audit blob `ddb3499270d595c51600c7f511124a4d1aa76adb` for metadata-only stops.
- M: 52 rows, `data/manual_candidates.json` at `39116073c38bf1deb560feb5790b1b9a7d9bf28d` (pre-receipt #33 HEAD).
- S: 34 rows, `data/manual_skill_candidates.json` on public main, unchanged in this review.
- 762 entries screened across all inputs; entries are not unique projects. Deduplication is by GitHub repository root, not by capability: distinct paths in a shared root are not silently removed. Upstream metadata lookup attempted for 156 unique repository roots; 152 resolved publicly and 4 did not. No candidate code was fetched or run by this batch lookup.
- External service terms and ambiguous source routes remain open before promotion. Earlier status notes and any exact pinned license receipts take precedence over a historical license string. 21st MCP hosted terms and component rights remain unverified; Anki's existing release/license evidence is not a clearance for the current upstream snapshot.
- Five source-only additions in [#37](https://github.com/MohammadRezaHalakoo/ashegh-ai-tool-atlas-/pull/37) await human editorial review. This receipt does not change or approve that diff. Roll back this screen by reverting its documentation commit.

## Outcomes

- `METADATA_GATE_REJECT`: 598
- `UPSTREAM_RESOLVED_NEEDS_TERMS`: 133
- `REDIRECT_REVIEW`: 2
- `HOLD_SCOPE`: 15
- `ROOT_SEEN`: 3
- `SOURCE_UNRESOLVED`: 5
- `NON_GITHUB_HOLD`: 1
- `DRAFT_37_PENDING_EDITOR`: 5

## Per-record receipt

Record indices are 1-based positions within the immutable snapshots above. A metadata stop is not a security judgment. No HOLD was converted to VERIFIED.

```tsv
record	status	next evidence
A001	METADATA_GATE_REJECT	insufficient-source-signal
A002	METADATA_GATE_REJECT	insufficient-source-signal
A003	METADATA_GATE_REJECT	insufficient-source-signal
A004	METADATA_GATE_REJECT	insufficient-source-signal
A005	METADATA_GATE_REJECT	insufficient-source-signal
A006	METADATA_GATE_REJECT	insufficient-source-signal
A007	METADATA_GATE_REJECT	insufficient-source-signal
A008	METADATA_GATE_REJECT	insufficient-source-signal
A009	METADATA_GATE_REJECT	insufficient-source-signal
A010	METADATA_GATE_REJECT	insufficient-source-signal
A011	METADATA_GATE_REJECT	insufficient-source-signal
A012	METADATA_GATE_REJECT	insufficient-source-signal
A013	METADATA_GATE_REJECT	insufficient-source-signal
A014	METADATA_GATE_REJECT	insufficient-source-signal
A015	METADATA_GATE_REJECT	insufficient-source-signal
A016	METADATA_GATE_REJECT	insufficient-source-signal
A017	METADATA_GATE_REJECT	insufficient-source-signal
A018	METADATA_GATE_REJECT	insufficient-source-signal
A019	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A020	METADATA_GATE_REJECT	insufficient-source-signal
A021	METADATA_GATE_REJECT	insufficient-source-signal
A022	METADATA_GATE_REJECT	insufficient-source-signal
A023	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A024	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A025	METADATA_GATE_REJECT	insufficient-source-signal
A026	METADATA_GATE_REJECT	archived-or-unknown
A027	METADATA_GATE_REJECT	insufficient-source-signal
A028	METADATA_GATE_REJECT	insufficient-source-signal
A029	METADATA_GATE_REJECT	insufficient-source-signal
A030	METADATA_GATE_REJECT	insufficient-source-signal
A031	METADATA_GATE_REJECT	insufficient-source-signal
A032	METADATA_GATE_REJECT	insufficient-source-signal
A033	METADATA_GATE_REJECT	insufficient-source-signal
A034	METADATA_GATE_REJECT	insufficient-source-signal
A035	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A036	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A037	METADATA_GATE_REJECT	insufficient-source-signal
A038	METADATA_GATE_REJECT	insufficient-source-signal
A039	METADATA_GATE_REJECT	insufficient-source-signal
A040	METADATA_GATE_REJECT	insufficient-source-signal
A041	METADATA_GATE_REJECT	insufficient-source-signal
A042	METADATA_GATE_REJECT	insufficient-source-signal
A043	METADATA_GATE_REJECT	insufficient-source-signal
A044	METADATA_GATE_REJECT	insufficient-source-signal
A045	METADATA_GATE_REJECT	archived-or-unknown
A046	METADATA_GATE_REJECT	insufficient-source-signal
A047	METADATA_GATE_REJECT	insufficient-source-signal
A048	METADATA_GATE_REJECT	insufficient-source-signal
A049	METADATA_GATE_REJECT	insufficient-source-signal
A050	METADATA_GATE_REJECT	insufficient-source-signal
A051	METADATA_GATE_REJECT	insufficient-source-signal
A052	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A053	METADATA_GATE_REJECT	archived-or-unknown
A054	METADATA_GATE_REJECT	archived-or-unknown
A055	METADATA_GATE_REJECT	archived-or-unknown
A056	METADATA_GATE_REJECT	archived-or-unknown
A057	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A058	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A059	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A060	METADATA_GATE_REJECT	insufficient-source-signal
A061	METADATA_GATE_REJECT	insufficient-source-signal
A062	METADATA_GATE_REJECT	insufficient-source-signal
A063	METADATA_GATE_REJECT	missing-description
A064	METADATA_GATE_REJECT	insufficient-source-signal
A065	METADATA_GATE_REJECT	insufficient-source-signal
A066	METADATA_GATE_REJECT	insufficient-source-signal
A067	METADATA_GATE_REJECT	insufficient-source-signal
A068	METADATA_GATE_REJECT	insufficient-source-signal
A069	METADATA_GATE_REJECT	insufficient-source-signal
A070	REDIRECT_REVIEW	upstream moved; verify exact identity
A071	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A072	METADATA_GATE_REJECT	insufficient-source-signal
A073	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A074	METADATA_GATE_REJECT	insufficient-source-signal
A075	METADATA_GATE_REJECT	insufficient-source-signal
A076	METADATA_GATE_REJECT	insufficient-source-signal
A077	METADATA_GATE_REJECT	insufficient-source-signal
A078	METADATA_GATE_REJECT	insufficient-source-signal
A079	METADATA_GATE_REJECT	insufficient-source-signal
A080	METADATA_GATE_REJECT	insufficient-source-signal
A081	METADATA_GATE_REJECT	insufficient-source-signal
A082	METADATA_GATE_REJECT	insufficient-source-signal
A083	METADATA_GATE_REJECT	insufficient-source-signal
A084	METADATA_GATE_REJECT	insufficient-source-signal
A085	METADATA_GATE_REJECT	insufficient-source-signal
A086	METADATA_GATE_REJECT	insufficient-source-signal
A087	METADATA_GATE_REJECT	insufficient-source-signal
A088	METADATA_GATE_REJECT	insufficient-source-signal
A089	METADATA_GATE_REJECT	insufficient-source-signal
A090	METADATA_GATE_REJECT	insufficient-source-signal
A091	METADATA_GATE_REJECT	insufficient-source-signal
A092	METADATA_GATE_REJECT	insufficient-source-signal
A093	METADATA_GATE_REJECT	insufficient-source-signal
A094	METADATA_GATE_REJECT	insufficient-source-signal
A095	METADATA_GATE_REJECT	insufficient-source-signal
A096	METADATA_GATE_REJECT	insufficient-source-signal
A097	METADATA_GATE_REJECT	archived-or-unknown
A098	METADATA_GATE_REJECT	missing-description
A099	METADATA_GATE_REJECT	missing-description
A100	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A101	METADATA_GATE_REJECT	insufficient-source-signal
A102	METADATA_GATE_REJECT	insufficient-source-signal
A103	METADATA_GATE_REJECT	insufficient-source-signal
A104	METADATA_GATE_REJECT	insufficient-source-signal
A105	METADATA_GATE_REJECT	insufficient-source-signal
A106	HOLD_SCOPE	permission, terms or risk review outstanding
A107	METADATA_GATE_REJECT	insufficient-source-signal
A108	METADATA_GATE_REJECT	archived-or-unknown
A109	METADATA_GATE_REJECT	insufficient-source-signal
A110	METADATA_GATE_REJECT	insufficient-source-signal
A111	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A112	METADATA_GATE_REJECT	insufficient-source-signal
A113	METADATA_GATE_REJECT	insufficient-source-signal
A114	METADATA_GATE_REJECT	insufficient-source-signal
A115	METADATA_GATE_REJECT	insufficient-source-signal
A116	METADATA_GATE_REJECT	insufficient-source-signal
A117	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A118	METADATA_GATE_REJECT	insufficient-source-signal
A119	METADATA_GATE_REJECT	insufficient-source-signal
A120	METADATA_GATE_REJECT	insufficient-source-signal
A121	METADATA_GATE_REJECT	insufficient-source-signal
A122	METADATA_GATE_REJECT	insufficient-source-signal
A123	METADATA_GATE_REJECT	insufficient-source-signal
A124	METADATA_GATE_REJECT	insufficient-source-signal
A125	METADATA_GATE_REJECT	insufficient-source-signal
A126	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A127	METADATA_GATE_REJECT	insufficient-source-signal
A128	METADATA_GATE_REJECT	insufficient-source-signal
A129	METADATA_GATE_REJECT	insufficient-source-signal
A130	METADATA_GATE_REJECT	insufficient-source-signal
A131	METADATA_GATE_REJECT	missing-description
A132	METADATA_GATE_REJECT	insufficient-source-signal
A133	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A134	METADATA_GATE_REJECT	insufficient-source-signal
A135	METADATA_GATE_REJECT	insufficient-source-signal
A136	METADATA_GATE_REJECT	missing-description
A137	METADATA_GATE_REJECT	insufficient-source-signal
A138	METADATA_GATE_REJECT	archived-or-unknown
A139	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A140	METADATA_GATE_REJECT	insufficient-source-signal
A141	METADATA_GATE_REJECT	insufficient-source-signal
A142	METADATA_GATE_REJECT	insufficient-source-signal
A143	METADATA_GATE_REJECT	insufficient-source-signal
A144	METADATA_GATE_REJECT	insufficient-source-signal
A145	METADATA_GATE_REJECT	insufficient-source-signal
A146	METADATA_GATE_REJECT	insufficient-source-signal
A147	METADATA_GATE_REJECT	insufficient-source-signal
A148	METADATA_GATE_REJECT	insufficient-source-signal
A149	METADATA_GATE_REJECT	insufficient-source-signal
A150	METADATA_GATE_REJECT	insufficient-source-signal
A151	METADATA_GATE_REJECT	insufficient-source-signal
A152	METADATA_GATE_REJECT	insufficient-source-signal
A153	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A154	METADATA_GATE_REJECT	insufficient-source-signal
A155	METADATA_GATE_REJECT	license-metadata-unavailable
A156	METADATA_GATE_REJECT	insufficient-source-signal
A157	METADATA_GATE_REJECT	insufficient-source-signal
A158	METADATA_GATE_REJECT	insufficient-source-signal
A159	METADATA_GATE_REJECT	insufficient-source-signal
A160	METADATA_GATE_REJECT	insufficient-source-signal
A161	METADATA_GATE_REJECT	insufficient-source-signal
A162	METADATA_GATE_REJECT	archived-or-unknown
A163	METADATA_GATE_REJECT	insufficient-source-signal
A164	METADATA_GATE_REJECT	insufficient-source-signal
A165	METADATA_GATE_REJECT	insufficient-source-signal
A166	METADATA_GATE_REJECT	insufficient-source-signal
A167	METADATA_GATE_REJECT	insufficient-source-signal
A168	METADATA_GATE_REJECT	insufficient-source-signal
A169	METADATA_GATE_REJECT	insufficient-source-signal
A170	METADATA_GATE_REJECT	insufficient-source-signal
A171	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A172	METADATA_GATE_REJECT	insufficient-source-signal
A173	METADATA_GATE_REJECT	insufficient-source-signal
A174	METADATA_GATE_REJECT	insufficient-source-signal
A175	METADATA_GATE_REJECT	insufficient-source-signal
A176	METADATA_GATE_REJECT	insufficient-source-signal
A177	METADATA_GATE_REJECT	insufficient-source-signal
A178	METADATA_GATE_REJECT	insufficient-source-signal
A179	METADATA_GATE_REJECT	insufficient-source-signal
A180	METADATA_GATE_REJECT	insufficient-source-signal
A181	METADATA_GATE_REJECT	insufficient-source-signal
A182	METADATA_GATE_REJECT	insufficient-source-signal
A183	METADATA_GATE_REJECT	insufficient-source-signal
A184	METADATA_GATE_REJECT	insufficient-source-signal
A185	METADATA_GATE_REJECT	insufficient-source-signal
A186	METADATA_GATE_REJECT	insufficient-source-signal
A187	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A188	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A189	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A190	METADATA_GATE_REJECT	insufficient-source-signal
A191	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A192	METADATA_GATE_REJECT	insufficient-source-signal
A193	METADATA_GATE_REJECT	insufficient-source-signal
A194	METADATA_GATE_REJECT	insufficient-source-signal
A195	METADATA_GATE_REJECT	insufficient-source-signal
A196	METADATA_GATE_REJECT	insufficient-source-signal
A197	METADATA_GATE_REJECT	insufficient-source-signal
A198	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A199	METADATA_GATE_REJECT	insufficient-source-signal
A200	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A201	METADATA_GATE_REJECT	insufficient-source-signal
A202	METADATA_GATE_REJECT	insufficient-source-signal
A203	METADATA_GATE_REJECT	insufficient-source-signal
A204	METADATA_GATE_REJECT	insufficient-source-signal
A205	METADATA_GATE_REJECT	insufficient-source-signal
A206	METADATA_GATE_REJECT	insufficient-source-signal
A207	METADATA_GATE_REJECT	insufficient-source-signal
A208	METADATA_GATE_REJECT	insufficient-source-signal
A209	METADATA_GATE_REJECT	insufficient-source-signal
A210	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A211	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A212	METADATA_GATE_REJECT	insufficient-source-signal
A213	METADATA_GATE_REJECT	insufficient-source-signal
A214	METADATA_GATE_REJECT	license-metadata-unavailable
A215	METADATA_GATE_REJECT	insufficient-source-signal
A216	METADATA_GATE_REJECT	missing-description
A217	METADATA_GATE_REJECT	insufficient-source-signal
A218	METADATA_GATE_REJECT	insufficient-source-signal
A219	METADATA_GATE_REJECT	insufficient-source-signal
A220	METADATA_GATE_REJECT	archived-or-unknown
A221	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A222	METADATA_GATE_REJECT	insufficient-source-signal
A223	METADATA_GATE_REJECT	insufficient-source-signal
A224	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A225	METADATA_GATE_REJECT	insufficient-source-signal
A226	METADATA_GATE_REJECT	insufficient-source-signal
A227	METADATA_GATE_REJECT	insufficient-source-signal
A228	HOLD_SCOPE	further safety or permitted-use review
A229	METADATA_GATE_REJECT	insufficient-source-signal
A230	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A231	METADATA_GATE_REJECT	insufficient-source-signal
A232	METADATA_GATE_REJECT	insufficient-source-signal
A233	METADATA_GATE_REJECT	insufficient-source-signal
A234	METADATA_GATE_REJECT	insufficient-source-signal
A235	METADATA_GATE_REJECT	archived-or-unknown
A236	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A237	METADATA_GATE_REJECT	insufficient-source-signal
A238	METADATA_GATE_REJECT	insufficient-source-signal
A239	METADATA_GATE_REJECT	insufficient-source-signal
A240	METADATA_GATE_REJECT	insufficient-source-signal
A241	METADATA_GATE_REJECT	insufficient-source-signal
A242	METADATA_GATE_REJECT	insufficient-source-signal
A243	METADATA_GATE_REJECT	insufficient-source-signal
A244	METADATA_GATE_REJECT	insufficient-source-signal
A245	METADATA_GATE_REJECT	insufficient-source-signal
A246	METADATA_GATE_REJECT	insufficient-source-signal
A247	METADATA_GATE_REJECT	insufficient-source-signal
A248	METADATA_GATE_REJECT	insufficient-source-signal
A249	METADATA_GATE_REJECT	insufficient-source-signal
A250	METADATA_GATE_REJECT	insufficient-source-signal
A251	METADATA_GATE_REJECT	insufficient-source-signal
A252	METADATA_GATE_REJECT	insufficient-source-signal
A253	METADATA_GATE_REJECT	insufficient-source-signal
A254	METADATA_GATE_REJECT	insufficient-source-signal
A255	METADATA_GATE_REJECT	insufficient-source-signal
A256	METADATA_GATE_REJECT	insufficient-source-signal
A257	METADATA_GATE_REJECT	insufficient-source-signal
A258	METADATA_GATE_REJECT	insufficient-source-signal
A259	METADATA_GATE_REJECT	insufficient-source-signal
A260	METADATA_GATE_REJECT	insufficient-source-signal
A261	METADATA_GATE_REJECT	insufficient-source-signal
A262	METADATA_GATE_REJECT	insufficient-source-signal
A263	METADATA_GATE_REJECT	insufficient-source-signal
A264	METADATA_GATE_REJECT	insufficient-source-signal
A265	METADATA_GATE_REJECT	insufficient-source-signal
A266	METADATA_GATE_REJECT	insufficient-source-signal
A267	METADATA_GATE_REJECT	insufficient-source-signal
A268	METADATA_GATE_REJECT	insufficient-source-signal
A269	METADATA_GATE_REJECT	insufficient-source-signal
A270	METADATA_GATE_REJECT	insufficient-source-signal
A271	METADATA_GATE_REJECT	insufficient-source-signal
A272	METADATA_GATE_REJECT	insufficient-source-signal
A273	METADATA_GATE_REJECT	insufficient-source-signal
A274	METADATA_GATE_REJECT	insufficient-source-signal
A275	METADATA_GATE_REJECT	insufficient-source-signal
A276	METADATA_GATE_REJECT	insufficient-source-signal
A277	METADATA_GATE_REJECT	missing-description
A278	METADATA_GATE_REJECT	insufficient-source-signal
A279	METADATA_GATE_REJECT	insufficient-source-signal
A280	METADATA_GATE_REJECT	insufficient-source-signal
A281	METADATA_GATE_REJECT	insufficient-source-signal
A282	METADATA_GATE_REJECT	insufficient-source-signal
A283	METADATA_GATE_REJECT	insufficient-source-signal
A284	METADATA_GATE_REJECT	insufficient-source-signal
A285	METADATA_GATE_REJECT	insufficient-source-signal
A286	METADATA_GATE_REJECT	insufficient-source-signal
A287	METADATA_GATE_REJECT	insufficient-source-signal
A288	METADATA_GATE_REJECT	insufficient-source-signal
A289	METADATA_GATE_REJECT	license-metadata-unavailable
A290	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A291	METADATA_GATE_REJECT	insufficient-source-signal
A292	METADATA_GATE_REJECT	insufficient-source-signal
A293	METADATA_GATE_REJECT	insufficient-source-signal
A294	METADATA_GATE_REJECT	insufficient-source-signal
A295	METADATA_GATE_REJECT	insufficient-source-signal
A296	METADATA_GATE_REJECT	insufficient-source-signal
A297	METADATA_GATE_REJECT	insufficient-source-signal
A298	METADATA_GATE_REJECT	insufficient-source-signal
A299	METADATA_GATE_REJECT	insufficient-source-signal
A300	METADATA_GATE_REJECT	insufficient-source-signal
A301	METADATA_GATE_REJECT	insufficient-source-signal
A302	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A303	METADATA_GATE_REJECT	insufficient-source-signal
A304	METADATA_GATE_REJECT	insufficient-source-signal
A305	METADATA_GATE_REJECT	insufficient-source-signal
A306	METADATA_GATE_REJECT	insufficient-source-signal
A307	METADATA_GATE_REJECT	insufficient-source-signal
A308	METADATA_GATE_REJECT	insufficient-source-signal
A309	METADATA_GATE_REJECT	insufficient-source-signal
A310	METADATA_GATE_REJECT	insufficient-source-signal
A311	METADATA_GATE_REJECT	license-metadata-unavailable
A312	METADATA_GATE_REJECT	insufficient-source-signal
A313	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A314	METADATA_GATE_REJECT	insufficient-source-signal
A315	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A316	METADATA_GATE_REJECT	insufficient-source-signal
A317	METADATA_GATE_REJECT	insufficient-source-signal
A318	METADATA_GATE_REJECT	insufficient-source-signal
A319	METADATA_GATE_REJECT	insufficient-source-signal
A320	METADATA_GATE_REJECT	insufficient-source-signal
A321	METADATA_GATE_REJECT	insufficient-source-signal
A322	METADATA_GATE_REJECT	missing-description
A323	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A324	METADATA_GATE_REJECT	insufficient-source-signal
A325	METADATA_GATE_REJECT	insufficient-source-signal
A326	METADATA_GATE_REJECT	archived-or-unknown
A327	METADATA_GATE_REJECT	insufficient-source-signal
A328	METADATA_GATE_REJECT	insufficient-source-signal
A329	METADATA_GATE_REJECT	insufficient-source-signal
A330	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A331	METADATA_GATE_REJECT	insufficient-source-signal
A332	METADATA_GATE_REJECT	insufficient-source-signal
A333	METADATA_GATE_REJECT	insufficient-source-signal
A334	METADATA_GATE_REJECT	insufficient-source-signal
A335	METADATA_GATE_REJECT	insufficient-source-signal
A336	METADATA_GATE_REJECT	insufficient-source-signal
A337	METADATA_GATE_REJECT	insufficient-source-signal
A338	METADATA_GATE_REJECT	insufficient-source-signal
A339	METADATA_GATE_REJECT	insufficient-source-signal
A340	METADATA_GATE_REJECT	insufficient-source-signal
A341	METADATA_GATE_REJECT	insufficient-source-signal
A342	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A343	METADATA_GATE_REJECT	insufficient-source-signal
A344	METADATA_GATE_REJECT	insufficient-source-signal
A345	METADATA_GATE_REJECT	insufficient-source-signal
A346	METADATA_GATE_REJECT	insufficient-source-signal
A347	METADATA_GATE_REJECT	insufficient-source-signal
A348	METADATA_GATE_REJECT	insufficient-source-signal
A349	METADATA_GATE_REJECT	insufficient-source-signal
A350	METADATA_GATE_REJECT	insufficient-source-signal
A351	METADATA_GATE_REJECT	insufficient-source-signal
A352	METADATA_GATE_REJECT	insufficient-source-signal
A353	METADATA_GATE_REJECT	insufficient-source-signal
A354	METADATA_GATE_REJECT	insufficient-source-signal
A355	METADATA_GATE_REJECT	insufficient-source-signal
A356	METADATA_GATE_REJECT	insufficient-source-signal
A357	METADATA_GATE_REJECT	insufficient-source-signal
A358	METADATA_GATE_REJECT	insufficient-source-signal
A359	METADATA_GATE_REJECT	insufficient-source-signal
A360	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A361	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A362	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A363	METADATA_GATE_REJECT	insufficient-source-signal
A364	METADATA_GATE_REJECT	insufficient-source-signal
A365	METADATA_GATE_REJECT	insufficient-source-signal
A366	METADATA_GATE_REJECT	insufficient-source-signal
A367	METADATA_GATE_REJECT	insufficient-source-signal
A368	METADATA_GATE_REJECT	insufficient-source-signal
A369	METADATA_GATE_REJECT	license-metadata-unavailable
A370	METADATA_GATE_REJECT	insufficient-source-signal
A371	METADATA_GATE_REJECT	insufficient-source-signal
A372	METADATA_GATE_REJECT	insufficient-source-signal
A373	METADATA_GATE_REJECT	insufficient-source-signal
A374	METADATA_GATE_REJECT	license-metadata-unavailable
A375	METADATA_GATE_REJECT	insufficient-source-signal
A376	METADATA_GATE_REJECT	insufficient-source-signal
A377	METADATA_GATE_REJECT	insufficient-source-signal
A378	METADATA_GATE_REJECT	insufficient-source-signal
A379	METADATA_GATE_REJECT	insufficient-source-signal
A380	METADATA_GATE_REJECT	insufficient-source-signal
A381	METADATA_GATE_REJECT	insufficient-source-signal
A382	METADATA_GATE_REJECT	insufficient-source-signal
A383	METADATA_GATE_REJECT	insufficient-source-signal
A384	METADATA_GATE_REJECT	insufficient-source-signal
A385	METADATA_GATE_REJECT	archived-or-unknown
A386	METADATA_GATE_REJECT	license-metadata-unavailable
A387	METADATA_GATE_REJECT	insufficient-source-signal
A388	METADATA_GATE_REJECT	insufficient-source-signal
A389	METADATA_GATE_REJECT	insufficient-source-signal
A390	METADATA_GATE_REJECT	insufficient-source-signal
A391	METADATA_GATE_REJECT	insufficient-source-signal
A392	METADATA_GATE_REJECT	insufficient-source-signal
A393	METADATA_GATE_REJECT	insufficient-source-signal
A394	METADATA_GATE_REJECT	insufficient-source-signal
A395	METADATA_GATE_REJECT	insufficient-source-signal
A396	METADATA_GATE_REJECT	insufficient-source-signal
A397	METADATA_GATE_REJECT	insufficient-source-signal
A398	METADATA_GATE_REJECT	insufficient-source-signal
A399	METADATA_GATE_REJECT	insufficient-source-signal
A400	METADATA_GATE_REJECT	insufficient-source-signal
A401	METADATA_GATE_REJECT	insufficient-source-signal
A402	METADATA_GATE_REJECT	insufficient-source-signal
A403	METADATA_GATE_REJECT	insufficient-source-signal
A404	METADATA_GATE_REJECT	insufficient-source-signal
A405	METADATA_GATE_REJECT	insufficient-source-signal
A406	METADATA_GATE_REJECT	insufficient-source-signal
A407	METADATA_GATE_REJECT	insufficient-source-signal
A408	METADATA_GATE_REJECT	insufficient-source-signal
A409	METADATA_GATE_REJECT	insufficient-source-signal
A410	METADATA_GATE_REJECT	insufficient-source-signal
A411	METADATA_GATE_REJECT	license-metadata-unavailable
A412	METADATA_GATE_REJECT	insufficient-source-signal
A413	METADATA_GATE_REJECT	insufficient-source-signal
A414	METADATA_GATE_REJECT	insufficient-source-signal
A415	METADATA_GATE_REJECT	insufficient-source-signal
A416	METADATA_GATE_REJECT	insufficient-source-signal
A417	METADATA_GATE_REJECT	license-metadata-unavailable
A418	METADATA_GATE_REJECT	insufficient-source-signal
A419	METADATA_GATE_REJECT	license-metadata-unavailable
A420	METADATA_GATE_REJECT	archived-or-unknown
A421	METADATA_GATE_REJECT	archived-or-unknown
A422	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A423	METADATA_GATE_REJECT	insufficient-source-signal
A424	METADATA_GATE_REJECT	insufficient-source-signal
A425	METADATA_GATE_REJECT	insufficient-source-signal
A426	METADATA_GATE_REJECT	insufficient-source-signal
A427	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A428	METADATA_GATE_REJECT	insufficient-source-signal
A429	METADATA_GATE_REJECT	insufficient-source-signal
A430	METADATA_GATE_REJECT	insufficient-source-signal
A431	METADATA_GATE_REJECT	insufficient-source-signal
A432	METADATA_GATE_REJECT	insufficient-source-signal
A433	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A434	METADATA_GATE_REJECT	archived-or-unknown
A435	METADATA_GATE_REJECT	insufficient-source-signal
A436	METADATA_GATE_REJECT	insufficient-source-signal
A437	METADATA_GATE_REJECT	insufficient-source-signal
A438	METADATA_GATE_REJECT	insufficient-source-signal
A439	METADATA_GATE_REJECT	insufficient-source-signal
A440	METADATA_GATE_REJECT	insufficient-source-signal
A441	METADATA_GATE_REJECT	insufficient-source-signal
A442	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A443	METADATA_GATE_REJECT	insufficient-source-signal
A444	HOLD_SCOPE	further safety or permitted-use review
A445	METADATA_GATE_REJECT	insufficient-source-signal
A446	METADATA_GATE_REJECT	insufficient-source-signal
A447	METADATA_GATE_REJECT	insufficient-source-signal
A448	METADATA_GATE_REJECT	insufficient-source-signal
A449	METADATA_GATE_REJECT	insufficient-source-signal
A450	METADATA_GATE_REJECT	insufficient-source-signal
A451	METADATA_GATE_REJECT	insufficient-source-signal
A452	METADATA_GATE_REJECT	insufficient-source-signal
A453	METADATA_GATE_REJECT	archived-or-unknown
A454	METADATA_GATE_REJECT	insufficient-source-signal
A455	METADATA_GATE_REJECT	insufficient-source-signal
A456	METADATA_GATE_REJECT	insufficient-source-signal
A457	METADATA_GATE_REJECT	license-metadata-unavailable
A458	METADATA_GATE_REJECT	insufficient-source-signal
A459	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A460	METADATA_GATE_REJECT	insufficient-source-signal
A461	METADATA_GATE_REJECT	missing-description
A462	METADATA_GATE_REJECT	insufficient-source-signal
A463	METADATA_GATE_REJECT	insufficient-source-signal
A464	METADATA_GATE_REJECT	insufficient-source-signal
A465	METADATA_GATE_REJECT	insufficient-source-signal
A466	METADATA_GATE_REJECT	insufficient-source-signal
A467	METADATA_GATE_REJECT	insufficient-source-signal
A468	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A469	METADATA_GATE_REJECT	insufficient-source-signal
A470	METADATA_GATE_REJECT	insufficient-source-signal
A471	METADATA_GATE_REJECT	insufficient-source-signal
A472	METADATA_GATE_REJECT	insufficient-source-signal
A473	METADATA_GATE_REJECT	insufficient-source-signal
A474	METADATA_GATE_REJECT	license-metadata-unavailable
A475	METADATA_GATE_REJECT	insufficient-source-signal
A476	METADATA_GATE_REJECT	insufficient-source-signal
A477	METADATA_GATE_REJECT	insufficient-source-signal
A478	METADATA_GATE_REJECT	insufficient-source-signal
A479	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A480	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A481	METADATA_GATE_REJECT	insufficient-source-signal
A482	METADATA_GATE_REJECT	insufficient-source-signal
A483	METADATA_GATE_REJECT	insufficient-source-signal
A484	METADATA_GATE_REJECT	insufficient-source-signal
A485	METADATA_GATE_REJECT	insufficient-source-signal
A486	METADATA_GATE_REJECT	missing-description
A487	METADATA_GATE_REJECT	insufficient-source-signal
A488	METADATA_GATE_REJECT	insufficient-source-signal
A489	METADATA_GATE_REJECT	insufficient-source-signal
A490	METADATA_GATE_REJECT	missing-description
A491	METADATA_GATE_REJECT	insufficient-source-signal
A492	METADATA_GATE_REJECT	insufficient-source-signal
A493	METADATA_GATE_REJECT	insufficient-source-signal
A494	METADATA_GATE_REJECT	license-metadata-unavailable
A495	METADATA_GATE_REJECT	insufficient-source-signal
A496	METADATA_GATE_REJECT	insufficient-source-signal
A497	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A498	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A499	METADATA_GATE_REJECT	insufficient-source-signal
A500	METADATA_GATE_REJECT	insufficient-source-signal
A501	METADATA_GATE_REJECT	insufficient-source-signal
A502	METADATA_GATE_REJECT	insufficient-source-signal
A503	METADATA_GATE_REJECT	insufficient-source-signal
A504	METADATA_GATE_REJECT	insufficient-source-signal
A505	METADATA_GATE_REJECT	insufficient-source-signal
A506	METADATA_GATE_REJECT	insufficient-source-signal
A507	METADATA_GATE_REJECT	insufficient-source-signal
A508	METADATA_GATE_REJECT	insufficient-source-signal
A509	METADATA_GATE_REJECT	insufficient-source-signal
A510	METADATA_GATE_REJECT	insufficient-source-signal
A511	METADATA_GATE_REJECT	insufficient-source-signal
A512	METADATA_GATE_REJECT	insufficient-source-signal
A513	METADATA_GATE_REJECT	missing-description
A514	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A515	METADATA_GATE_REJECT	insufficient-source-signal
A516	METADATA_GATE_REJECT	insufficient-source-signal
A517	METADATA_GATE_REJECT	insufficient-source-signal
A518	METADATA_GATE_REJECT	insufficient-source-signal
A519	METADATA_GATE_REJECT	insufficient-source-signal
A520	METADATA_GATE_REJECT	insufficient-source-signal
A521	METADATA_GATE_REJECT	insufficient-source-signal
A522	METADATA_GATE_REJECT	insufficient-source-signal
A523	METADATA_GATE_REJECT	insufficient-source-signal
A524	METADATA_GATE_REJECT	insufficient-source-signal
A525	METADATA_GATE_REJECT	insufficient-source-signal
A526	METADATA_GATE_REJECT	insufficient-source-signal
A527	METADATA_GATE_REJECT	license-metadata-unavailable
A528	METADATA_GATE_REJECT	insufficient-source-signal
A529	METADATA_GATE_REJECT	insufficient-source-signal
A530	METADATA_GATE_REJECT	insufficient-source-signal
A531	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A532	METADATA_GATE_REJECT	insufficient-source-signal
A533	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A534	METADATA_GATE_REJECT	insufficient-source-signal
A535	METADATA_GATE_REJECT	insufficient-source-signal
A536	METADATA_GATE_REJECT	insufficient-source-signal
A537	METADATA_GATE_REJECT	insufficient-source-signal
A538	METADATA_GATE_REJECT	insufficient-source-signal
A539	METADATA_GATE_REJECT	insufficient-source-signal
A540	METADATA_GATE_REJECT	insufficient-source-signal
A541	METADATA_GATE_REJECT	insufficient-source-signal
A542	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A543	METADATA_GATE_REJECT	insufficient-source-signal
A544	METADATA_GATE_REJECT	insufficient-source-signal
A545	METADATA_GATE_REJECT	insufficient-source-signal
A546	METADATA_GATE_REJECT	insufficient-source-signal
A547	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A548	METADATA_GATE_REJECT	insufficient-source-signal
A549	METADATA_GATE_REJECT	insufficient-source-signal
A550	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A551	METADATA_GATE_REJECT	insufficient-source-signal
A552	METADATA_GATE_REJECT	archived-or-unknown
A553	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A554	METADATA_GATE_REJECT	insufficient-source-signal
A555	METADATA_GATE_REJECT	license-metadata-unavailable
A556	METADATA_GATE_REJECT	insufficient-source-signal
A557	METADATA_GATE_REJECT	insufficient-source-signal
A558	METADATA_GATE_REJECT	insufficient-source-signal
A559	METADATA_GATE_REJECT	insufficient-source-signal
A560	METADATA_GATE_REJECT	insufficient-source-signal
A561	METADATA_GATE_REJECT	insufficient-source-signal
A562	METADATA_GATE_REJECT	insufficient-source-signal
A563	METADATA_GATE_REJECT	insufficient-source-signal
A564	METADATA_GATE_REJECT	insufficient-source-signal
A565	METADATA_GATE_REJECT	insufficient-source-signal
A566	METADATA_GATE_REJECT	insufficient-source-signal
A567	METADATA_GATE_REJECT	insufficient-source-signal
A568	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A569	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A570	METADATA_GATE_REJECT	missing-description
A571	METADATA_GATE_REJECT	insufficient-source-signal
A572	METADATA_GATE_REJECT	insufficient-source-signal
A573	METADATA_GATE_REJECT	insufficient-source-signal
A574	METADATA_GATE_REJECT	insufficient-source-signal
A575	METADATA_GATE_REJECT	insufficient-source-signal
A576	METADATA_GATE_REJECT	insufficient-source-signal
A577	METADATA_GATE_REJECT	insufficient-source-signal
A578	METADATA_GATE_REJECT	insufficient-source-signal
A579	METADATA_GATE_REJECT	insufficient-source-signal
A580	METADATA_GATE_REJECT	insufficient-source-signal
A581	METADATA_GATE_REJECT	insufficient-source-signal
A582	METADATA_GATE_REJECT	insufficient-source-signal
A583	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A584	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A585	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A586	METADATA_GATE_REJECT	insufficient-source-signal
A587	METADATA_GATE_REJECT	insufficient-source-signal
A588	METADATA_GATE_REJECT	missing-description
A589	METADATA_GATE_REJECT	insufficient-source-signal
A590	METADATA_GATE_REJECT	insufficient-source-signal
A591	METADATA_GATE_REJECT	insufficient-source-signal
A592	METADATA_GATE_REJECT	insufficient-source-signal
A593	METADATA_GATE_REJECT	insufficient-source-signal
A594	METADATA_GATE_REJECT	insufficient-source-signal
A595	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A596	METADATA_GATE_REJECT	insufficient-source-signal
A597	METADATA_GATE_REJECT	insufficient-source-signal
A598	METADATA_GATE_REJECT	insufficient-source-signal
A599	METADATA_GATE_REJECT	insufficient-source-signal
A600	METADATA_GATE_REJECT	insufficient-source-signal
A601	METADATA_GATE_REJECT	insufficient-source-signal
A602	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A603	METADATA_GATE_REJECT	insufficient-source-signal
A604	METADATA_GATE_REJECT	insufficient-source-signal
A605	METADATA_GATE_REJECT	insufficient-source-signal
A606	METADATA_GATE_REJECT	insufficient-source-signal
A607	METADATA_GATE_REJECT	insufficient-source-signal
A608	METADATA_GATE_REJECT	insufficient-source-signal
A609	METADATA_GATE_REJECT	insufficient-source-signal
A610	METADATA_GATE_REJECT	insufficient-source-signal
A611	METADATA_GATE_REJECT	insufficient-source-signal
A612	METADATA_GATE_REJECT	insufficient-source-signal
A613	METADATA_GATE_REJECT	insufficient-source-signal
A614	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A615	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A616	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A617	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A618	METADATA_GATE_REJECT	insufficient-source-signal
A619	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A620	METADATA_GATE_REJECT	insufficient-source-signal
A621	METADATA_GATE_REJECT	insufficient-source-signal
A622	METADATA_GATE_REJECT	insufficient-source-signal
A623	METADATA_GATE_REJECT	insufficient-source-signal
A624	METADATA_GATE_REJECT	insufficient-source-signal
A625	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A626	METADATA_GATE_REJECT	insufficient-source-signal
A627	METADATA_GATE_REJECT	insufficient-source-signal
A628	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A629	METADATA_GATE_REJECT	insufficient-source-signal
A630	METADATA_GATE_REJECT	license-metadata-unavailable
A631	METADATA_GATE_REJECT	insufficient-source-signal
A632	METADATA_GATE_REJECT	insufficient-source-signal
A633	METADATA_GATE_REJECT	missing-description
A634	METADATA_GATE_REJECT	insufficient-source-signal
A635	METADATA_GATE_REJECT	insufficient-source-signal
A636	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A637	METADATA_GATE_REJECT	insufficient-source-signal
A638	METADATA_GATE_REJECT	insufficient-source-signal
A639	METADATA_GATE_REJECT	insufficient-source-signal
A640	METADATA_GATE_REJECT	insufficient-source-signal
A641	METADATA_GATE_REJECT	insufficient-source-signal
A642	METADATA_GATE_REJECT	insufficient-source-signal
A643	METADATA_GATE_REJECT	insufficient-source-signal
A644	METADATA_GATE_REJECT	insufficient-source-signal
A645	METADATA_GATE_REJECT	insufficient-source-signal
A646	METADATA_GATE_REJECT	insufficient-source-signal
A647	METADATA_GATE_REJECT	insufficient-source-signal
A648	METADATA_GATE_REJECT	insufficient-source-signal
A649	METADATA_GATE_REJECT	insufficient-source-signal
A650	METADATA_GATE_REJECT	insufficient-source-signal
A651	METADATA_GATE_REJECT	insufficient-source-signal
A652	METADATA_GATE_REJECT	insufficient-source-signal
A653	METADATA_GATE_REJECT	insufficient-source-signal
A654	METADATA_GATE_REJECT	insufficient-source-signal
A655	METADATA_GATE_REJECT	insufficient-source-signal
A656	METADATA_GATE_REJECT	insufficient-source-signal
A657	METADATA_GATE_REJECT	insufficient-source-signal
A658	METADATA_GATE_REJECT	insufficient-source-signal
A659	METADATA_GATE_REJECT	insufficient-source-signal
A660	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
A661	METADATA_GATE_REJECT	insufficient-source-signal
A662	METADATA_GATE_REJECT	insufficient-source-signal
A663	METADATA_GATE_REJECT	insufficient-source-signal
A664	METADATA_GATE_REJECT	insufficient-source-signal
A665	METADATA_GATE_REJECT	insufficient-source-signal
A666	METADATA_GATE_REJECT	insufficient-source-signal
A667	METADATA_GATE_REJECT	archived-or-unknown
A668	METADATA_GATE_REJECT	insufficient-source-signal
A669	METADATA_GATE_REJECT	insufficient-source-signal
A670	METADATA_GATE_REJECT	insufficient-source-signal
A671	METADATA_GATE_REJECT	insufficient-source-signal
A672	METADATA_GATE_REJECT	insufficient-source-signal
A673	METADATA_GATE_REJECT	insufficient-source-signal
A674	METADATA_GATE_REJECT	insufficient-source-signal
A675	METADATA_GATE_REJECT	missing-description
A676	METADATA_GATE_REJECT	insufficient-source-signal
M001	ROOT_SEEN	shared repository root; preserve individual queue record
M002	HOLD_SCOPE	permission, terms or risk review outstanding
M003	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M004	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M005	SOURCE_UNRESOLVED	canonical public repository not confirmed or already in live catalog; verify before review
M006	HOLD_SCOPE	permission, terms or risk review outstanding
M007	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M008	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M009	HOLD_SCOPE	permission, terms or risk review outstanding
M010	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M011	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M012	SOURCE_UNRESOLVED	canonical public repository not confirmed or already in live catalog; verify before review
M013	SOURCE_UNRESOLVED	canonical public repository not confirmed or already in live catalog; verify before review
M014	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M015	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M016	SOURCE_UNRESOLVED	canonical public repository not confirmed or already in live catalog; verify before review
M017	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M018	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M019	HOLD_SCOPE	permission, terms or risk review outstanding
M020	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M021	REDIRECT_REVIEW	upstream moved; verify exact identity
M022	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M023	NON_GITHUB_HOLD	verify original publisher/terms directly
M024	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M025	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M026	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M027	HOLD_SCOPE	permission, terms or risk review outstanding
M028	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M029	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M030	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M031	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M032	HOLD_SCOPE	permission, terms or risk review outstanding
M033	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M034	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M035	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M036	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M037	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M038	HOLD_SCOPE	permission, terms or risk review outstanding
M039	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M040	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M041	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M042	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M043	DRAFT_37_PENDING_EDITOR	pinned README and root license reviewed; runtime NOT_RUN
M044	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M045	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M046	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M047	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
M048	DRAFT_37_PENDING_EDITOR	pinned README and root license reviewed; runtime NOT_RUN
M049	HOLD_SCOPE	permission, terms or risk review outstanding
M050	DRAFT_37_PENDING_EDITOR	pinned README and root license reviewed; runtime NOT_RUN
M051	DRAFT_37_PENDING_EDITOR	pinned README and root license reviewed; runtime NOT_RUN
M052	DRAFT_37_PENDING_EDITOR	pinned README and root license reviewed; runtime NOT_RUN
S001	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S002	HOLD_SCOPE	permission, terms or risk review outstanding
S003	HOLD_SCOPE	permission, terms or risk review outstanding
S004	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S005	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S006	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S007	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S008	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S009	ROOT_SEEN	shared repository root; preserve individual queue record
S010	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S011	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S012	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S013	ROOT_SEEN	shared repository root; preserve individual queue record
S014	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S015	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S016	HOLD_SCOPE	further safety or permitted-use review
S017	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S018	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S019	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S020	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S021	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S022	HOLD_SCOPE	permission, terms or risk review outstanding
S023	SOURCE_UNRESOLVED	canonical public repository not confirmed or already in live catalog; verify before review
S024	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S025	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S026	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S027	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S028	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S029	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S030	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S031	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S032	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S033	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
S034	UPSTREAM_RESOLVED_NEEDS_TERMS	public source exists; pinned license, terms and suitability not cleared
```
