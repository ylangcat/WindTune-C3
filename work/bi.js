const b = await eda.dmt_Board.getCurrentBoardInfo();
const all = await eda.dmt_Board.getAllBoardsInfo();
return { b, all };
