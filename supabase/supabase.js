import { supabase } from "../supabase/supabase.js";

const SUPABASE_URL = "https://rfrlupnlfalkrjuznkwj.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_t5Bjv5m7RcQdC5J9tN_5PA_noKeqYGq";

export const supabase = createClient(
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY
);
