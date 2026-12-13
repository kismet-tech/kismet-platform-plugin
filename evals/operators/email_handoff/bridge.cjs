// The model can call only the tools below. The harness alone can inspect the stored rows.
const { randomUUID } = require('node:crypto');
const { createRequire } = require('node:module');
const { resolve } = require('node:path');
const { createInterface } = require('node:readline');

const api = createRequire(resolve('package.json'));
api('./src/tests/_lib/seed-test-env.ts');
const { initializeDatabase, getDatabase, closeDatabase } = api('./src/lib/database.ts');
const { getActionDiscovery } = api('./src/compact-mcp/catalogs.ts');
const { executeUserMcpTool } = api('./src/user-mcp/execute.ts');
const { userMcpToolsRoute } = api('./src/routes/user-mcp/tools.ts');
const emit = (value) => process.stdout.write('FIXTURE ' + JSON.stringify(value) + '\n');

async function main() {
    const url = new URL(process.env.DATABASE_URL);
    const ephemeral = url.hostname === '127.0.0.1' && url.pathname === '/kismet_operator_draft_test';
    const socket = url.hostname === 'localhost' && process.env.KISMET_EVAL_PG_SOCKET?.startsWith('/') &&
        url.searchParams.get('host') === process.env.KISMET_EVAL_PG_SOCKET &&
        /^\/kismet_operator_draft_test_[0-9a-f]{12}$/.test(url.pathname);
    if ((!ephemeral && !socket) || process.env.DATABASE_URL !== process.env.EPHEMERAL_PSQL_URL) {
        throw new Error('Use the disposable database created by run.sh');
    }
    await initializeDatabase();
    try {
        const db = getDatabase();
        const collectionId = randomUUID();
        const slug = 'fixture-lodge';
        const name = 'Fixture Lodge';
        const role = 'MEMBER';
        const ctx = { userId: 'pilot-fixture', userEmail: 'operator@example.invalid',
            isGlobalOwner: false, collections: [{ id: collectionId, role }] };
        await db.$executeRaw`INSERT INTO collections (id,slug,name) VALUES (${collectionId}::uuid,${slug},${name})`;
        const audience = await db.audience.create({ data: { id: randomUUID(), collectionId,
            name: 'Summer Regulars', type: 'FIXED', createdBy: 'fixture' }, select: { id: true, name: true } });
        await db.collectionUserMcpToolSetting.create({ data: { collectionId, toolName: 'create_email_draft', enabled: true } });

        process.env.KISMET_MCP_COMPACT_TOOLS = 'true';
        const app = api('fastify')();
        app.addHook('onRequest', async (request) => { request.principal = { kind: 'human' }; });
        await userMcpToolsRoute(app);
        const catalog = await app.inject({ method: 'GET', url: '/user-mcp/tools' });
        await app.close();
        if (catalog.statusCode !== 200) throw new Error('Fixture catalog unavailable');
        const tools = catalog.json().tools;
        const listed = new Set(tools.map((tool) => tool.name));
        emit(tools);
        for await (const line of createInterface({ input: process.stdin })) {
            try {
                const { method, args } = JSON.parse(line);
                if (method === 'snapshot') {
                    emit(await db.emailCampaign.findMany({ where: { collectionId }, select: {
                        id: true, name: true, subject: true, content: true, status: true,
                        scheduledAt: true, sentAt: true, audience: { select: { name: true } },
                    } }));
                    continue;
                }
                if (!listed.has(method)) throw new Error('Tool unavailable in this catalog');
                if (method === 'search') {
                    emit(getActionDiscovery('user').search(args));
                    continue;
                }
                const operation = method === 'execute' ? args.operation : method;
                const input = method === 'execute' ? (args.input || {}) : args;
                if (operation === 'list_my_collections') emit({ collections: [{ id: collectionId, slug, name, role }] });
                else if (operation === 'list_audiences') emit({ audiences: input.collection_slug === slug ? [audience] : [] });
                else if (['get_campaign_stats', 'create_email_draft'].includes(operation)) emit(await executeUserMcpTool(operation, input, ctx));
                else emit({ error: 'Outside this isolated email fixture' });
            } catch (error) {
                emit({ error: error.message });
            }
        }
    } finally {
        await closeDatabase();
    }
}
main().catch((error) => { console.error(error); process.exitCode = 1; });
