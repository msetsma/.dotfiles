return {
    {
        'nvim-treesitter/nvim-treesitter',
        branch = 'main',
        lazy = false, -- main branch does not support lazy-loading
        build = ':TSUpdate',
        config = function()
            local ts = require('nvim-treesitter')
            ts.install({
                'bash',
                'c',
                'dockerfile',
                'go',
                'html',
                'json',
                'lua',
                'markdown',
                'markdown_inline',
                'python',
                'rust',
                'terraform',
                'toml',
                'yaml',
            })

            -- Highlight every buffer with a parser, installing missing ones on first open
            vim.api.nvim_create_autocmd('FileType', {
                callback = function(args)
                    local lang = vim.treesitter.language.get_lang(args.match)
                    if not lang then
                        return
                    end
                    local start = function()
                        if vim.api.nvim_buf_is_valid(args.buf) then
                            pcall(vim.treesitter.start, args.buf, lang)
                        end
                    end
                    if
                        vim.tbl_contains(ts.get_installed(), lang)
                        or not vim.tbl_contains(ts.get_available(), lang)
                    then
                        start()
                    else
                        ts.install(lang):await(vim.schedule_wrap(start))
                    end
                end,
            })
        end,
    },

    {
        'nvim-treesitter/nvim-treesitter-textobjects',
        branch = 'main',
        config = function()
            require('nvim-treesitter-textobjects').setup({ select = { lookahead = true } })
            local select = require('nvim-treesitter-textobjects.select')
            for keys, capture in pairs({
                ['aa'] = '@parameter.outer',
                ['ia'] = '@parameter.inner',
                ['af'] = '@function.outer',
                ['if'] = '@function.inner',
                ['ac'] = '@class.outer',
                ['ic'] = '@class.inner',
            }) do
                vim.keymap.set({ 'x', 'o' }, keys, function()
                    select.select_textobject(capture, 'textobjects')
                end)
            end
        end,
    },

    {
        'nvim-treesitter/nvim-treesitter-context',
        config = function()
            local tc = require('treesitter-context')
            tc.setup({
                enable = true,
                max_lines = 5,
                min_window_height = 0,
                line_numbers = true,
                multiline_threshold = 20,
                trim_scope = 'outer',
                mode = 'cursor',
                separator = '-',
                zindex = 20,
            })
            vim.keymap.set('n', '<leader>ct', tc.toggle, { silent = true })
            vim.keymap.set('n', '<leader>cu', tc.go_to_context, { silent = true })
        end,
    },
}
