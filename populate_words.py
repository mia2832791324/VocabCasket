"""
填充程序员常用单词到数据库
用于演示和测试应用功能
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from services.database import get_database

# 程序员常用单词数据
PROGRAMMER_WORDS = [
    # ========== 基础编程术语 ==========
    {
        "word": "variable",
        "translation": "变量；可变的",
        "phonetic": "/ˈveəriəbl/",
        "example": "Declare a variable to store the user's name.",
        "group": "基础术语"
    },
    {
        "word": "function",
        "translation": "函数；功能",
        "phonetic": "/ˈfʌŋkʃn/",
        "example": "This function returns the sum of two numbers.",
        "group": "基础术语"
    },
    {
        "word": "parameter",
        "translation": "参数",
        "phonetic": "/pəˈræmɪtə/",
        "example": "Pass the filename as a parameter to the function.",
        "group": "基础术语"
    },
    {
        "word": "argument",
        "translation": "参数；论点",
        "phonetic": "/ˈɑːɡjumənt/",
        "example": "The function accepts three arguments.",
        "group": "基础术语"
    },
    {
        "word": "array",
        "translation": "数组",
        "phonetic": "/əˈreɪ/",
        "example": "Store the list of items in an array.",
        "group": "基础术语"
    },
    {
        "word": "string",
        "translation": "字符串",
        "phonetic": "/strɪŋ/",
        "example": "Convert the number to a string.",
        "group": "基础术语"
    },
    {
        "word": "integer",
        "translation": "整数",
        "phonetic": "/ˈɪntɪdʒə/",
        "example": "The variable stores an integer value.",
        "group": "基础术语"
    },
    {
        "word": "boolean",
        "translation": "布尔值",
        "phonetic": "/ˈbuːliən/",
        "example": "A boolean can only be true or false.",
        "group": "基础术语"
    },
    {
        "word": "loop",
        "translation": "循环",
        "phonetic": "/luːp/",
        "example": "Use a loop to iterate through the array.",
        "group": "基础术语"
    },
    {
        "word": "iteration",
        "translation": "迭代；循环",
        "phonetic": "/ˌɪtəˈreɪʃn/",
        "example": "Each iteration processes one element.",
        "group": "基础术语"
    },
    {
        "word": "condition",
        "translation": "条件",
        "phonetic": "/kənˈdɪʃn/",
        "example": "Check the condition before executing the code.",
        "group": "基础术语"
    },
    {
        "word": "statement",
        "translation": "语句；声明",
        "phonetic": "/ˈsteɪtmənt/",
        "example": "Write an if statement to handle the error.",
        "group": "基础术语"
    },
    {
        "word": "expression",
        "translation": "表达式",
        "phonetic": "/ɪkˈspreʃn/",
        "example": "Evaluate the expression and return the result.",
        "group": "基础术语"
    },
    {
        "word": "syntax",
        "translation": "语法",
        "phonetic": "/ˈsɪntæks/",
        "example": "There's a syntax error in your code.",
        "group": "基础术语"
    },
    {
        "word": "compile",
        "translation": "编译",
        "phonetic": "/kəmˈpaɪl/",
        "example": "Compile the source code before running.",
        "group": "基础术语"
    },
    
    # ========== 面向对象编程 ==========
    {
        "word": "class",
        "translation": "类",
        "phonetic": "/klɑːs/",
        "example": "Define a class to represent a user.",
        "group": "面向对象"
    },
    {
        "word": "object",
        "translation": "对象",
        "phonetic": "/ˈɒbdʒɪkt/",
        "example": "Create an object from the class.",
        "group": "面向对象"
    },
    {
        "word": "instance",
        "translation": "实例",
        "phonetic": "/ˈɪnstəns/",
        "example": "Each instance has its own properties.",
        "group": "面向对象"
    },
    {
        "word": "method",
        "translation": "方法",
        "phonetic": "/ˈmeθəd/",
        "example": "Call the method to update the data.",
        "group": "面向对象"
    },
    {
        "word": "property",
        "translation": "属性",
        "phonetic": "/ˈprɒpəti/",
        "example": "Access the property using dot notation.",
        "group": "面向对象"
    },
    {
        "word": "attribute",
        "translation": "属性；特性",
        "phonetic": "/ˈætrɪbjuːt/",
        "example": "Set the attribute value in the constructor.",
        "group": "面向对象"
    },
    {
        "word": "inheritance",
        "translation": "继承",
        "phonetic": "/ɪnˈherɪtəns/",
        "example": "Use inheritance to extend the base class.",
        "group": "面向对象"
    },
    {
        "word": "polymorphism",
        "translation": "多态",
        "phonetic": "/ˌpɒlɪˈmɔːfɪzəm/",
        "example": "Polymorphism allows different implementations.",
        "group": "面向对象"
    },
    {
        "word": "encapsulation",
        "translation": "封装",
        "phonetic": "/ɪnˌkæpsjuˈleɪʃn/",
        "example": "Encapsulation hides the internal details.",
        "group": "面向对象"
    },
    {
        "word": "abstract",
        "translation": "抽象的",
        "phonetic": "/ˈæbstrækt/",
        "example": "Define an abstract class for the interface.",
        "group": "面向对象"
    },
    {
        "word": "interface",
        "translation": "接口",
        "phonetic": "/ˈɪntəfeɪs/",
        "example": "Implement the interface in your class.",
        "group": "面向对象"
    },
    {
        "word": "constructor",
        "translation": "构造函数",
        "phonetic": "/kənˈstrʌktə/",
        "example": "Initialize variables in the constructor.",
        "group": "面向对象"
    },
    
    # ========== 数据结构 ==========
    {
        "word": "stack",
        "translation": "栈",
        "phonetic": "/stæk/",
        "example": "Push the element onto the stack.",
        "group": "数据结构"
    },
    {
        "word": "queue",
        "translation": "队列",
        "phonetic": "/kjuː/",
        "example": "Add the task to the message queue.",
        "group": "数据结构"
    },
    {
        "word": "dictionary",
        "translation": "字典；词典",
        "phonetic": "/ˈdɪkʃənri/",
        "example": "Store key-value pairs in a dictionary.",
        "group": "数据结构"
    },
    {
        "word": "hash",
        "translation": "哈希；散列",
        "phonetic": "/hæʃ/",
        "example": "Use a hash function to generate the key.",
        "group": "数据结构"
    },
    {
        "word": "tree",
        "translation": "树",
        "phonetic": "/triː/",
        "example": "Traverse the tree using recursion.",
        "group": "数据结构"
    },
    {
        "word": "node",
        "translation": "节点",
        "phonetic": "/nəʊd/",
        "example": "Each node contains a value and references.",
        "group": "数据结构"
    },
    {
        "word": "graph",
        "translation": "图",
        "phonetic": "/ɡrɑːf/",
        "example": "Represent the network as a graph.",
        "group": "数据结构"
    },
    {
        "word": "algorithm",
        "translation": "算法",
        "phonetic": "/ˈælɡərɪðəm/",
        "example": "Implement the sorting algorithm.",
        "group": "数据结构"
    },
    {
        "word": "recursion",
        "translation": "递归",
        "phonetic": "/rɪˈkɜːʃn/",
        "example": "Solve the problem using recursion.",
        "group": "数据结构"
    },
    
    # ========== 开发流程 ==========
    {
        "word": "debug",
        "translation": "调试",
        "phonetic": "/diːˈbʌɡ/",
        "example": "Debug the code to find the issue.",
        "group": "开发流程"
    },
    {
        "word": "deploy",
        "translation": "部署",
        "phonetic": "/dɪˈplɔɪ/",
        "example": "Deploy the application to the server.",
        "group": "开发流程"
    },
    {
        "word": "commit",
        "translation": "提交",
        "phonetic": "/kəˈmɪt/",
        "example": "Commit your changes to the repository.",
        "group": "开发流程"
    },
    {
        "word": "merge",
        "translation": "合并",
        "phonetic": "/mɜːdʒ/",
        "example": "Merge the feature branch into main.",
        "group": "开发流程"
    },
    {
        "word": "branch",
        "translation": "分支",
        "phonetic": "/brɑːntʃ/",
        "example": "Create a new branch for the feature.",
        "group": "开发流程"
    },
    {
        "word": "repository",
        "translation": "仓库；存储库",
        "phonetic": "/rɪˈpɒzɪtri/",
        "example": "Clone the repository to your local machine.",
        "group": "开发流程"
    },
    {
        "word": "refactor",
        "translation": "重构",
        "phonetic": "/riːˈfæktə/",
        "example": "Refactor the code to improve readability.",
        "group": "开发流程"
    },
    {
        "word": "optimize",
        "translation": "优化",
        "phonetic": "/ˈɒptɪmaɪz/",
        "example": "Optimize the query for better performance.",
        "group": "开发流程"
    },
    {
        "word": "implement",
        "translation": "实现；实施",
        "phonetic": "/ˈɪmplɪment/",
        "example": "Implement the feature according to the spec.",
        "group": "开发流程"
    },
    {
        "word": "integrate",
        "translation": "集成；整合",
        "phonetic": "/ˈɪntɪɡreɪt/",
        "example": "Integrate the API with the frontend.",
        "group": "开发流程"
    },
    
    # ========== API与网络 ==========
    {
        "word": "request",
        "translation": "请求",
        "phonetic": "/rɪˈkwest/",
        "example": "Send a GET request to the API.",
        "group": "API与网络"
    },
    {
        "word": "response",
        "translation": "响应",
        "phonetic": "/rɪˈspɒns/",
        "example": "Parse the JSON response from the server.",
        "group": "API与网络"
    },
    {
        "word": "endpoint",
        "translation": "端点；接口地址",
        "phonetic": "/ˈendpɔɪnt/",
        "example": "Define the API endpoint for user data.",
        "group": "API与网络"
    },
    {
        "word": "authentication",
        "translation": "认证；身份验证",
        "phonetic": "/ɔːˌθentɪˈkeɪʃn/",
        "example": "Implement authentication using JWT tokens.",
        "group": "API与网络"
    },
    {
        "word": "authorization",
        "translation": "授权",
        "phonetic": "/ˌɔːθəraɪˈzeɪʃn/",
        "example": "Check authorization before accessing resources.",
        "group": "API与网络"
    },
    {
        "word": "token",
        "translation": "令牌；标记",
        "phonetic": "/ˈtəʊkən/",
        "example": "Include the access token in the header.",
        "group": "API与网络"
    },
    {
        "word": "payload",
        "translation": "有效载荷；数据体",
        "phonetic": "/ˈpeɪləʊd/",
        "example": "Send the user data in the request payload.",
        "group": "API与网络"
    },
    {
        "word": "callback",
        "translation": "回调",
        "phonetic": "/ˈkɔːlbæk/",
        "example": "Pass a callback function to handle the result.",
        "group": "API与网络"
    },
    {
        "word": "asynchronous",
        "translation": "异步的",
        "phonetic": "/eɪˈsɪŋkrənəs/",
        "example": "Use asynchronous calls for better performance.",
        "group": "API与网络"
    },
    {
        "word": "synchronous",
        "translation": "同步的",
        "phonetic": "/ˈsɪŋkrənəs/",
        "example": "Synchronous operations block the main thread.",
        "group": "API与网络"
    },
    
    # ========== 数据库 ==========
    {
        "word": "database",
        "translation": "数据库",
        "phonetic": "/ˈdeɪtəbeɪs/",
        "example": "Connect to the database server.",
        "group": "数据库"
    },
    {
        "word": "query",
        "translation": "查询",
        "phonetic": "/ˈkwɪəri/",
        "example": "Execute the SQL query to fetch data.",
        "group": "数据库"
    },
    {
        "word": "schema",
        "translation": "模式；架构",
        "phonetic": "/ˈskiːmə/",
        "example": "Define the database schema first.",
        "group": "数据库"
    },
    {
        "word": "table",
        "translation": "表",
        "phonetic": "/ˈteɪbl/",
        "example": "Create a table to store user information.",
        "group": "数据库"
    },
    {
        "word": "index",
        "translation": "索引",
        "phonetic": "/ˈɪndeks/",
        "example": "Add an index to improve query speed.",
        "group": "数据库"
    },
    {
        "word": "transaction",
        "translation": "事务",
        "phonetic": "/trænˈzækʃn/",
        "example": "Wrap the operations in a transaction.",
        "group": "数据库"
    },
    {
        "word": "migrate",
        "translation": "迁移",
        "phonetic": "/maɪˈɡreɪt/",
        "example": "Migrate the database to the new version.",
        "group": "数据库"
    },
    
    # ========== 错误处理 ==========
    {
        "word": "exception",
        "translation": "异常",
        "phonetic": "/ɪkˈsepʃn/",
        "example": "Catch the exception and handle it properly.",
        "group": "错误处理"
    },
    {
        "word": "error",
        "translation": "错误",
        "phonetic": "/ˈerə/",
        "example": "Log the error message for debugging.",
        "group": "错误处理"
    },
    {
        "word": "bug",
        "translation": "程序错误；漏洞",
        "phonetic": "/bʌɡ/",
        "example": "Found a bug in the login module.",
        "group": "错误处理"
    },
    {
        "word": "validate",
        "translation": "验证",
        "phonetic": "/ˈvælɪdeɪt/",
        "example": "Validate the input before processing.",
        "group": "错误处理"
    },
    {
        "word": "handle",
        "translation": "处理",
        "phonetic": "/ˈhændl/",
        "example": "Handle the error gracefully.",
        "group": "错误处理"
    },
    
    # ========== 常用动词 ==========
    {
        "word": "initialize",
        "translation": "初始化",
        "phonetic": "/ɪˈnɪʃəlaɪz/",
        "example": "Initialize the application settings.",
        "group": "常用动词"
    },
    {
        "word": "execute",
        "translation": "执行",
        "phonetic": "/ˈeksɪkjuːt/",
        "example": "Execute the command in the terminal.",
        "group": "常用动词"
    },
    {
        "word": "render",
        "translation": "渲染",
        "phonetic": "/ˈrendə/",
        "example": "Render the component to the DOM.",
        "group": "常用动词"
    },
    {
        "word": "parse",
        "translation": "解析",
        "phonetic": "/pɑːz/",
        "example": "Parse the JSON string into an object.",
        "group": "常用动词"
    },
    {
        "word": "fetch",
        "translation": "获取",
        "phonetic": "/fetʃ/",
        "example": "Fetch data from the remote server.",
        "group": "常用动词"
    },
    {
        "word": "invoke",
        "translation": "调用",
        "phonetic": "/ɪnˈvəʊk/",
        "example": "Invoke the method with the given parameters.",
        "group": "常用动词"
    },
    {
        "word": "define",
        "translation": "定义",
        "phonetic": "/dɪˈfaɪn/",
        "example": "Define the constants at the top of the file.",
        "group": "常用动词"
    },
    {
        "word": "declare",
        "translation": "声明",
        "phonetic": "/dɪˈkleə/",
        "example": "Declare the variable before using it.",
        "group": "常用动词"
    },
    {
        "word": "assign",
        "translation": "赋值；分配",
        "phonetic": "/əˈsaɪn/",
        "example": "Assign the value to the variable.",
        "group": "常用动词"
    },
    {
        "word": "iterate",
        "translation": "迭代",
        "phonetic": "/ˈɪtəreɪt/",
        "example": "Iterate through each element in the list.",
        "group": "常用动词"
    },
    
    # ========== 架构与设计 ==========
    {
        "word": "architecture",
        "translation": "架构",
        "phonetic": "/ˈɑːkɪtektʃə/",
        "example": "Design the system architecture carefully.",
        "group": "架构设计"
    },
    {
        "word": "component",
        "translation": "组件",
        "phonetic": "/kəmˈpəʊnənt/",
        "example": "Create a reusable component for the button.",
        "group": "架构设计"
    },
    {
        "word": "module",
        "translation": "模块",
        "phonetic": "/ˈmɒdjuːl/",
        "example": "Import the module at the top of the file.",
        "group": "架构设计"
    },
    {
        "word": "dependency",
        "translation": "依赖",
        "phonetic": "/dɪˈpendənsi/",
        "example": "Install the project dependencies first.",
        "group": "架构设计"
    },
    {
        "word": "framework",
        "translation": "框架",
        "phonetic": "/ˈfreɪmwɜːk/",
        "example": "Choose the right framework for the project.",
        "group": "架构设计"
    },
    {
        "word": "library",
        "translation": "库",
        "phonetic": "/ˈlaɪbrəri/",
        "example": "Use a library to simplify the task.",
        "group": "架构设计"
    },
    {
        "word": "pattern",
        "translation": "模式",
        "phonetic": "/ˈpætn/",
        "example": "Apply the singleton pattern here.",
        "group": "架构设计"
    },
    {
        "word": "scalable",
        "translation": "可扩展的",
        "phonetic": "/ˈskeɪləbl/",
        "example": "Build a scalable solution for the future.",
        "group": "架构设计"
    },
    {
        "word": "maintainable",
        "translation": "可维护的",
        "phonetic": "/meɪnˈteɪnəbl/",
        "example": "Write maintainable code with clear comments.",
        "group": "架构设计"
    },
    {
        "word": "deprecated",
        "translation": "已弃用的",
        "phonetic": "/ˈdeprəkeɪtɪd/",
        "example": "This method is deprecated, use the new one.",
        "group": "架构设计"
    },
]


def populate_words():
    """填充单词到数据库"""
    db = get_database()
    
    print("开始填充程序员常用单词...")
    print("-" * 50)
    
    success_count = 0
    skip_count = 0
    
    for word_data in PROGRAMMER_WORDS:
        word = word_data["word"]
        translation = word_data["translation"]
        phonetic = word_data.get("phonetic", "")
        example = word_data.get("example", "")
        group_name = word_data.get("group", "")
        
        # 查找或创建分组
        group_id = None
        if group_name:
            groups = db.get_all_groups()
            for gid, gname, _, _ in groups:
                if gname == group_name:
                    group_id = gid
                    break
            
            if group_id is None:
                # 创建新分组
                colors = {
                    "基础术语": "#4a90d9",
                    "面向对象": "#9b59b6",
                    "数据结构": "#e67e22",
                    "开发流程": "#27ae60",
                    "API与网络": "#3498db",
                    "数据库": "#e74c3c",
                    "错误处理": "#f39c12",
                    "常用动词": "#1abc9c",
                    "架构设计": "#8e44ad",
                }
                color = colors.get(group_name, "#4a90d9")
                group_id = db.add_group(group_name, color)
                if group_id > 0:
                    print(f"创建分组: {group_name}")
        
        # 添加单词
        if db.add_word(word, translation, phonetic, group_id, example):
            success_count += 1
            print(f"  + {word}: {translation}")
        else:
            skip_count += 1
    
    print("-" * 50)
    print(f"填充完成！成功: {success_count}, 跳过: {skip_count}")
    print(f"总计: {db.get_word_count()} 个单词")
    
    db.close()


if __name__ == "__main__":
    populate_words()
