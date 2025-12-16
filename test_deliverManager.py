import unittest
import logging
import time
from io import StringIO
from deliverManager import (
    KitchenObjectSO, RecipeSO, RecipeListSO, PlateKitchenObject,
    KitchenGameManager, DeliveryManager, Event, EventArgs
)


# テスト用のログハンドラー
class LogCapture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records = []
    
    def emit(self, record):
        self.records.append(record)


class TestKitchenObjectSO(unittest.TestCase):
    """KitchenObjectSOのテスト"""
    
    def test_valid_kitchen_object(self):
        """有効なキッチンオブジェクトの作成"""
        obj = KitchenObjectSO("Tomato", 1)
        self.assertEqual(obj.name, "Tomato")
        self.assertEqual(obj.object_id, 1)
    
    def test_empty_name_raises_error(self):
        """空の名前でエラー"""
        with self.assertRaises(ValueError):
            KitchenObjectSO("", 1)
    
    def test_negative_id_raises_error(self):
        """負のIDでエラー"""
        with self.assertRaises(ValueError):
            KitchenObjectSO("Tomato", -1)
    
    def test_hashable(self):
        """ハッシュ化可能"""
        obj1 = KitchenObjectSO("Tomato", 1)
        obj2 = KitchenObjectSO("Tomato", 1)
        # セット作成可能
        s = {obj1, obj2}
        self.assertEqual(len(s), 1)


class TestRecipeSO(unittest.TestCase):
    """RecipeSOのテスト"""
    
    def test_valid_recipe(self):
        """有効なレシピの作成"""
        ingredients = [KitchenObjectSO("Tomato", 1), KitchenObjectSO("Lettuce", 2)]
        recipe = RecipeSO("Salad", ingredients)
        self.assertEqual(recipe.name, "Salad")
        self.assertEqual(len(recipe.kitchen_object_so_list), 2)
    
    def test_empty_name_raises_error(self):
        """空の名前でエラー"""
        with self.assertRaises(ValueError):
            RecipeSO("", [])
    
    def test_invalid_ingredients_type_raises_error(self):
        """無効な材料型でエラー"""
        with self.assertRaises(TypeError):
            RecipeSO("Salad", "not a list")


class TestPlateKitchenObject(unittest.TestCase):
    """PlateKitchenObjectのテスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        self.plate = PlateKitchenObject()
        self.tomato = KitchenObjectSO("Tomato", 1)
    
    def test_add_kitchen_object(self):
        """キッチンオブジェクトの追加"""
        self.plate.add_kitchen_object(self.tomato)
        ingredients = self.plate.get_kitchen_object_so_list()
        self.assertEqual(len(ingredients), 1)
        self.assertEqual(ingredients[0].name, "Tomato")
    
    def test_add_invalid_type_raises_error(self):
        """無効な型でエラー"""
        with self.assertRaises(TypeError):
            self.plate.add_kitchen_object("not an object")
    
    def test_get_returns_copy(self):
        """リストのコピーを返す"""
        self.plate.add_kitchen_object(self.tomato)
        ingredients1 = self.plate.get_kitchen_object_so_list()
        ingredients2 = self.plate.get_kitchen_object_so_list()
        self.assertIsNot(ingredients1, ingredients2)
        self.assertEqual(ingredients1, ingredients2)
    
    def test_clear(self):
        """クリア機能"""
        self.plate.add_kitchen_object(self.tomato)
        self.plate.clear()
        ingredients = self.plate.get_kitchen_object_so_list()
        self.assertEqual(len(ingredients), 0)


class TestKitchenGameManager(unittest.TestCase):
    """KitchenGameManagerのテスト"""
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        KitchenGameManager.reset_instance()
    
    def test_singleton_pattern(self):
        """Singletonパターンの動作"""
        manager1 = KitchenGameManager.get_instance()
        manager2 = KitchenGameManager.get_instance()
        self.assertIs(manager1, manager2)
    
    def test_game_state_management(self):
        """ゲーム状態の管理"""
        manager = KitchenGameManager.get_instance()
        self.assertFalse(manager.is_game_playing())
        
        manager.start_game()
        self.assertTrue(manager.is_game_playing())
        
        manager.stop_game()
        self.assertFalse(manager.is_game_playing())
    
    def test_direct_instantiation(self):
        """直接インスタンス化"""
        manager1 = KitchenGameManager(use_singleton=False)
        manager2 = KitchenGameManager(use_singleton=False)
        self.assertIsNot(manager1, manager2)


class TestEvent(unittest.TestCase):
    """Eventクラスのテスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        self.event = Event()
        self.called_with = []
    
    def handler1(self, sender, args):
        """テスト用ハンドラー1"""
        self.called_with.append(('handler1', sender, args))
    
    def handler2(self, sender, args):
        """テスト用ハンドラー2"""
        self.called_with.append(('handler2', sender, args))
    
    def test_add_and_invoke_handler(self):
        """ハンドラーの追加と呼び出し"""
        self.event.add_handler(self.handler1)
        self.event.invoke(self, EventArgs())
        
        self.assertEqual(len(self.called_with), 1)
        self.assertEqual(self.called_with[0][0], 'handler1')
    
    def test_multiple_handlers(self):
        """複数ハンドラーの呼び出し"""
        self.event.add_handler(self.handler1)
        self.event.add_handler(self.handler2)
        self.event.invoke(self, EventArgs())
        
        self.assertEqual(len(self.called_with), 2)
    
    def test_remove_handler(self):
        """ハンドラーの削除"""
        self.event.add_handler(self.handler1)
        self.event.remove_handler(self.handler1)
        self.event.invoke(self, EventArgs())
        
        self.assertEqual(len(self.called_with), 0)
    
    def test_duplicate_handler_not_added(self):
        """重複ハンドラーは追加されない"""
        self.event.add_handler(self.handler1)
        self.event.add_handler(self.handler1)
        self.event.invoke(self, EventArgs())
        
        self.assertEqual(len(self.called_with), 1)


class TestDeliveryManager(unittest.TestCase):
    """DeliveryManagerのテスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        KitchenGameManager.reset_instance()
        
        # テストレシピ
        self.tomato = KitchenObjectSO("Tomato", 1)
        self.lettuce = KitchenObjectSO("Lettuce", 2)
        self.bread = KitchenObjectSO("Bread", 3)
        
        self.salad_recipe = RecipeSO("Salad", [self.tomato, self.lettuce])
        self.sandwich_recipe = RecipeSO("Sandwich", [self.bread, self.tomato, self.lettuce])
        
        self.recipe_list = RecipeListSO([self.salad_recipe, self.sandwich_recipe])
        self.delivery_manager = DeliveryManager(self.recipe_list)
        
        self.game_manager = KitchenGameManager(use_singleton=False)
    
    def test_initialization(self):
        """初期化"""
        self.assertEqual(self.delivery_manager.get_successful_recipes_amount(), 0)
        self.assertEqual(len(self.delivery_manager.get_waiting_recipe_so_list()), 0)
    
    def test_init_with_none_raises_error(self):
        """Noneで初期化はエラー"""
        with self.assertRaises(ValueError):
            DeliveryManager(None)
    
    def test_init_with_invalid_type_raises_error(self):
        """無効な型で初期化はエラー"""
        with self.assertRaises(TypeError):
            DeliveryManager("not a list")
    
    def test_init_with_empty_recipe_list_raises_error(self):
        """空のレシピリストでエラー"""
        empty_list = RecipeListSO([])
        with self.assertRaises(ValueError):
            DeliveryManager(empty_list)
    
    def test_successful_delivery(self):
        """成功した配達"""
        # ゲーム開始
        self.game_manager.start_game()
        
        # レシピ生成
        self.delivery_manager.update(self.game_manager)
        
        # 皿にサラダの材料を追加
        plate = PlateKitchenObject()
        plate.add_kitchen_object(self.tomato)
        plate.add_kitchen_object(self.lettuce)
        
        # 配達
        result = self.delivery_manager.deliver_recipe(plate)
        
        self.assertTrue(result)
        self.assertEqual(self.delivery_manager.get_successful_recipes_amount(), 1)
    
    def test_failed_delivery(self):
        """失敗した配達"""
        # ゲーム開始
        self.game_manager.start_game()
        
        # レシピ生成
        self.delivery_manager.update(self.game_manager)
        
        # 皿に間違った材料を追加
        plate = PlateKitchenObject()
        plate.add_kitchen_object(self.bread)  # サラダではなくパン
        
        # 配達
        result = self.delivery_manager.deliver_recipe(plate)
        
        self.assertFalse(result)
        self.assertEqual(self.delivery_manager.get_successful_recipes_amount(), 0)
    
    def test_deliver_recipe_with_none_raises_error(self):
        """Noneの皿でエラー"""
        with self.assertRaises(ValueError):
            self.delivery_manager.deliver_recipe(None)
    
    def test_deliver_recipe_with_invalid_type_raises_error(self):
        """無効な型の皿でエラー"""
        with self.assertRaises(TypeError):
            self.delivery_manager.deliver_recipe("not a plate")
    
    def test_success_rate(self):
        """成功率の計算"""
        self.game_manager.start_game()
        self.delivery_manager.update(self.game_manager)
        
        # 1回目: 成功
        plate1 = PlateKitchenObject()
        plate1.add_kitchen_object(self.tomato)
        plate1.add_kitchen_object(self.lettuce)
        self.delivery_manager.deliver_recipe(plate1)
        
        # 2回目: 失敗
        plate2 = PlateKitchenObject()
        plate2.add_kitchen_object(self.bread)
        self.delivery_manager.deliver_recipe(plate2)
        
        rate = self.delivery_manager.get_success_rate()
        self.assertAlmostEqual(rate, 0.5)
    
    def test_success_rate_with_no_deliveries_raises_error(self):
        """配達なしで成功率取得はエラー"""
        with self.assertRaises(ValueError):
            self.delivery_manager.get_success_rate()
    
    def test_reset(self):
        """リセット機能"""
        self.game_manager.start_game()
        self.delivery_manager.update(self.game_manager)
        
        plate = PlateKitchenObject()
        plate.add_kitchen_object(self.tomato)
        plate.add_kitchen_object(self.lettuce)
        self.delivery_manager.deliver_recipe(plate)
        
        self.assertEqual(self.delivery_manager.get_successful_recipes_amount(), 1)
        self.assertEqual(self.delivery_manager.get_total_deliveries_attempted(), 1)
        
        self.delivery_manager.reset()
        
        self.assertEqual(self.delivery_manager.get_successful_recipes_amount(), 0)
        self.assertEqual(self.delivery_manager.get_total_deliveries_attempted(), 0)
    
    def test_update_with_invalid_type_raises_error(self):
        """無効な型でupdateはエラー"""
        with self.assertRaises(TypeError):
            self.delivery_manager.update("not a manager")
    
    def test_recipe_match_performance(self):
        """レシピマッチングのパフォーマンス"""
        # 大量の材料でテスト
        ingredients = [KitchenObjectSO(f"Ingredient{i}", i) for i in range(100)]
        recipe = RecipeSO("BigRecipe", ingredients)
        plate = PlateKitchenObject()
        for ing in ingredients:
            plate.add_kitchen_object(ing)
        
        # パフォーマンステスト（1秒以内）
        start = time.time()
        recipe_list = RecipeListSO([recipe])
        dm = DeliveryManager(recipe_list)
        dm._waiting_recipe_so_list.append(recipe)
        dm.deliver_recipe(plate)
        elapsed = time.time() - start
        
        self.assertLess(elapsed, 1.0)


class TestIntegration(unittest.TestCase):
    """統合テスト"""
    
    def setUp(self):
        """テスト前のセットアップ"""
        KitchenGameManager.reset_instance()
    
    def test_full_workflow(self):
        """完全なワークフロー"""
        # データ準備
        tomato = KitchenObjectSO("Tomato", 1)
        lettuce = KitchenObjectSO("Lettuce", 2)
        bread = KitchenObjectSO("Bread", 3)
        
        salad_recipe = RecipeSO("Salad", [tomato, lettuce])
        sandwich_recipe = RecipeSO("Sandwich", [bread, tomato, lettuce])
        recipe_list = RecipeListSO([salad_recipe, sandwich_recipe])
        
        # マネージャー初期化
        game_manager = KitchenGameManager.get_instance()
        delivery_manager = DeliveryManager(recipe_list)
        
        # ゲーム開始
        game_manager.start_game()
        
        # イベントハンドラー
        events_triggered = []
        
        def on_spawned(sender, args):
            events_triggered.append('spawned')
        
        def on_success(sender, args):
            events_triggered.append('success')
        
        def on_failed(sender, args):
            events_triggered.append('failed')
        
        delivery_manager.on_recipe_spawned.add_handler(on_spawned)
        delivery_manager.on_recipe_success.add_handler(on_success)
        delivery_manager.on_recipe_failed.add_handler(on_failed)
        
        # 更新
        delivery_manager.update(game_manager)
        self.assertIn('spawned', events_triggered)
        
        # 配達
        plate = PlateKitchenObject()
        plate.add_kitchen_object(tomato)
        plate.add_kitchen_object(lettuce)
        
        result = delivery_manager.deliver_recipe(plate)
        self.assertTrue(result)
        self.assertIn('success', events_triggered)


if __name__ == '__main__':
    unittest.main(verbosity=2)
