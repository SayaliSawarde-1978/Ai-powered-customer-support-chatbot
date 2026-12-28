import { createClient } from
'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm';

const supabaseUrl = "https://rfrlupnlfalkrjuznkwj.supabase.co";
const supabaseKey = "sb_publishable_t5Bjv5m7RcQdC5J9tN_5PA_noKeqYGq";

export const supabase = createClient(
    supabaseUrl,
    supabaseKey
);
